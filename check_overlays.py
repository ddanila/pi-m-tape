#!/usr/bin/env python3
"""Run the six overlays from memory.txt and compare them with a description.

The description (function `expected`) follows the independent review by Leo,
31 December 2026. The emulator is our own: it was written from the instruction
meanings in disasm.py, not from Leo's s5emu. The main program is not on the
tape, so its routines are stand-ins that follow Leo's reading of their use.
"""
import random
from disasm import mem, BLOCKS, RUN

ENTRY = {slot: (base, n) for base, (slot, n) in BLOCKS.items()}
CONTROL = 0xFF00                                    # any free address for the cell at R4
EXITS = (0x1000, 0x1276, 0x127E, 0x1282)
signed = lambda v: v - 0x10000 if v & 0x8000 else v


def exchange(kind, address=None, value=None, source=None, **_):
    """Project emulator events onto the observable interface, excluding CPU RAM."""
    if (kind in ('memory-read', 'memory-write') and source != 'ram') or kind in (
            'xm-read', 'xm-write', 'device-read', 'device-write', 'device-command',
            'device-wait', 'exit'):
        event = dict(kind=kind, address=address)
        if value is not None:
            event['value'] = value
        return event


def run(slot, r6, r7, xm, readings, seen, *, trace=None, exchanges=None,
        overrides=None, limit=400000, run_base=RUN, port_read=None):
    """Optionally supply logical port samples by address instead of the default polls."""
    base, n = ENTRY[slot]
    overrides = {} if overrides is None else overrides
    if limit <= 0:
        raise ValueError('instruction limit must be positive')
    if any(not base <= address < base + n or not 0 <= value <= 0xFFFF
           for address, value in overrides.items()):
        raise ValueError('overrides must be words inside the selected overlay')
    ram = [0] * 128
    if run_base % 2 or run_base < 32 or run_base + 2 * n > len(ram) * 2:
        raise ValueError('overlay must fit above the register file in word-aligned RAM')
    for i in range(n):
        ram[run_base // 2 + i] = overrides.get(base + i, mem[base + i])
    log, readings, polls = [], iter(readings), [0]
    flag = 0                                        # 0 zero, 1 negative, 2 positive, 3 overflow

    def emit(kind, **fields):
        if exchanges is not None:
            event = exchange(kind, **fields)
            if event is not None:
                exchanges.append(event)
        if trace is not None:
            runtime_pc = ram[0]
            trace.append(dict(sequence=len(trace), kind=kind, slot=slot,
                              pc=runtime_pc, registers=list(ram[:16]), result=flag,
                              **fields))

    def load(a):
        if a < 256:
            value = ram[a // 2]
        elif port_read is not None and a in (0xEF7C, 0xEFE6):
            value = port_read(a)
            if not isinstance(value, int) or not 0 <= value <= 0xFFFF:
                raise ValueError('port sample must be a word')
        elif a == 0xEF7C:                           # paced input: each wait passes on its second poll
            polls[0] += 1
            value = 0x20 if polls[0] // 2 % 2 == 0 else 0
        elif a == 0xEFE6:
            polls[0] += 1
            value = int(polls[0] % 3 == 0)
        else:
            raise ValueError('read %04X' % a)
        emit('memory-read', address=a, value=value,
             source='ram' if a < 256 else 'device-stand-in')
        return value

    def store(a, v):
        # 1978 §2.4.2: even ГР first reads the port. No sampled value
        # is known. Keep this distinct from software polls and the R4 stub.
        if a >= 0xE000 and a != CONTROL and trace is not None:
            emit('port-pre-read', address=a, source='instruction-model')
        emit('memory-write', address=a, value=v,
             source='ram' if a < 256 else 'device-stand-in')
        if a < 256:
            ram[a // 2] = v
        else:
            log.append((a, v))

    def result(v):
        nonlocal flag
        flag = 0 if v & 0xFFFF == 0 else 1 if v & 0x8000 else 2
        return v & 0xFFFF

    def add(a, b):
        nonlocal flag
        v = result(a + b)
        if not -0x8000 <= signed(a) + signed(b) < 0x8000:
            flag = 3
        return v

    ram[4], ram[6], ram[7], ram[0] = CONTROL, r6, r7, run_base
    for _ in range(limit):
        pc = ram[0]
        if pc >= 0x1000:
            if pc in EXITS:
                emit('exit', address=pc)
                return pc, ram, log
            emit('resident-enter', address=pc, source='stand-in')
            if pc == 0x10B8:
                address = ram[1]
                ram[1] = xm.get(address, 0)
                emit('xm-read', address=address, value=ram[1], source='stand-in')
            elif pc == 0x10A4:
                xm[ram[5]] = ram[1]
                emit('xm-write', address=ram[5], value=ram[1], source='stand-in')
            elif pc == 0x106C:
                ram[1] = next(readings)
                log.append(('read', ram[3]))
                emit('device-read', address=ram[3], value=ram[1], source='stand-in')
            elif pc == 0x1090:
                log.append(('write', ram[3], ram[1]))
                emit('device-write', address=ram[3], value=ram[1], source='stand-in')
            elif pc == 0x1042:
                log.append(('command', ram[3]))
                emit('device-command', address=ram[3], source='stand-in')
            elif pc == 0x1072:
                emit('device-wait', address=ram[3], source='stand-in')
            else:
                raise ValueError('call %04X' % pc)
            ram[0] = ram[2]
            emit('resident-return', address=pc, source='stand-in')
            continue
        seen.add((slot, pc))
        w = ram[pc // 2]
        emit('instruction', tape_address=base + (pc - run_base) // 2, word=w)
        ram[0] = pc + 2
        op, mod, a, b = w >> 12, w >> 8 & 15, w >> 4 & 15, w & 15
        if op >= 14:
            if mod >> (3 - flag) & 1:
                ram[0] += (w & 255) - (256 if op == 15 else 0)
            continue
        if op == 0:
            if mod == 3:
                ram[a] = result(ram[a] << b)
            elif mod == 4:
                ram[a] = result(ram[a] >> b)
            elif mod == 6:
                v = 0 if b & 8 else ram[a]
                v = v ^ 0xFFFF if b & 4 else v
                ram[a] = add(v, 1 if b & 2 else 0xFFFF if b & 1 else 0)
            elif mod == 13:
                r, d = ram[ram[0] // 2] >> 4 & 15, signed(ram[a])
                ram[0] += 2
                v = signed(ram[r])
                # 1978 pp. 53–54. Give the magnitude rule priority
                # at 0/0. The sign of a valid quotient comes from both inputs.
                if b and abs(v) >= abs(d):
                    ram[r], flag = 0, 3
                elif b:
                    q = abs(v) * 32768 // abs(d)
                    ram[r] = result(-q if v * d < 0 else q)
                else:
                    ram[r] = result(v * d >> 15)
            else:
                raise ValueError('%04X' % w)
            continue
        if mod == 1 and b == 0 or mod == 5 and b == 0:
            word = ram[ram[0] // 2]
            ram[0] += 2
            where = word if mod == 5 else None
            get = lambda: load(word) if mod == 5 else word
        elif mod == 0:
            where, get = 2 * b, lambda: ram[b]
        elif mod == 1:
            where = ram[b]
            ram[b] += 2
            get = lambda: load(where)
        elif mod == 4:
            where, get = ram[b], lambda: load(ram[b])
        else:
            raise ValueError('%04X' % w)
        if op == 9:
            store(where, ram[a])
        elif op == 8:
            ram[a] = get()
        elif op == 12:
            target = get()
            ram[a] = ram[0]
            ram[0] = target
        elif op == 1:
            ram[a] = add(ram[a], get())
        elif op in (2, 3):
            v = get()
            d = signed(ram[a]) - signed(v)
            r = result(d)
            flag = flag if -0x8000 <= d < 0x8000 else 3
            if op == 2:
                ram[a] = r
        elif op == 4:
            ram[a] = result(ram[a] | get())
        elif op == 5:
            ram[a] = result(ram[a] & get())
        elif op == 11:
            ram[a] = result(ram[a] << (get() & 15))
        else:
            raise ValueError('%04X' % w)
    raise RuntimeError('no exit')


def fix(v):
    return v + 0x7004 & 0xFFFF if v & 0x8000 else v


def expected(slot, r6, r7, xm, rd, *, exchanges=None):
    """Model the order of exchanges independently of the instruction stream."""
    rd, out, leave = iter(rd), [], 0x1000

    def send(kind, address, value=None):
        if exchanges is not None:
            event = dict(kind=kind, address=address)
            if value is not None:
                event['value'] = value
            exchanges.append(event)

    def read(device):
        value = next(rd)
        send('device-read', device, value)
        return value

    def write(device, value):
        out.append(('write', device, value))
        send('device-write', device, value)

    def fetch(address):
        value = xm.get(address, 0)
        send('xm-read', address, value)
        return value

    def put(address, value):
        xm[address] = value
        send('xm-write', address, value)

    def control(value):
        send('memory-write', CONTROL, value)

    def timer(low):
        # The stand-in raises C on the third poll. No physical timing inferred.
        for address, value in ((0xEFFE, 0xBB), (0xEFE6, 0xBB), (0xEFE4, 1),
                               (0xEFE2, 15), (0xEFE0, low)):
            send('memory-write', address, value)
        for value in (0, 0, 1):
            send('memory-read', 0xEFE6, value)
        control(0)

    def record(w):
        for mask in (7, 0x38, 0x1C0, 0xE00):
            last = mask == 0xE00
            if last or w & mask:
                write(0xBB, (0xE000 if last else 0xA000) | (w & mask))
                control(0xBB)
                timer(4)
        timer(0)

    if slot == 1:
        for bit in range(15, 10, -1):
            if r6 >> bit & 1:
                selector = 0xFF ^ (1 << (bit - 8))
                out.append((0xFF78, selector))
                send('memory-write', 0xFF78, selector)
                control(0xB1B5)
                control(0)
                value = read(0xD900)
                control(0xB1)
                control(0)
                put(r7, value)
                r7 = r7 + 1 & 0xFFFF
    elif slot == 2:
        if r6 & 0x80:
            leave = 0x1276
            if read(0x8901) & 0x3000 != 0x1000:
                put(r7, fetch(r7) | 0x800)
        else:
            w = fetch(r7)
            v = w & 0x3FF
            if w & 0x800:
                v = v * 0x400 if v < 0x10 else 0x4000
            write(0xBA, v)
    elif slot == 7:
        a = fix(read(0xE940))
        send('device-command', 0xA904)
        send('device-wait', 0xA904)
        b = fix(read(0xE940))
        if r6 & 0x10:
            r = a - b
        else:
            x, y = signed(a), signed(b)
            q = 0 if abs(y) >= abs(x) else abs(y) * 32768 // abs(x) * (1 if x * y >= 0 else -1)
            r = q * signed(r7) >> 15
        put(r6 >> 8 & 15, r & 0xFFFF)
    elif slot == 9:
        n, m = r6 >> 8 & 15, r6 >> 4 & 15
        if m == 0:
            n = n or 65536  # post-tested word counter
            for i in range(n):
                # Before each sample wait for low. Only re-arm between samples.
                for level in (0x20, 0):
                    send('memory-read', 0xEF7C, level)
                control(0)
                read(0xE940)
                put(r7, fix(read(0xE940)))
                r7 = r7 + 1 & 0xFFFF
                if i + 1 < n:
                    for level in (0, 0x20):
                        send('memory-read', 0xEF7C, level)
                    control(0)
        else:
            # EA02 skips negation only for zero or positive. Overflow
            # takes the negate path. E206 then accepts only positive as bad.
            d = signed(fetch(m)) - signed(fetch(n))
            magnitude = d if 0 <= d < 32768 else signed(-d & 0xFFFF)
            excess = magnitude - signed(fetch(r7 >> 12))
            put(r7 & 0xFFF, 0x2000 if 0 < excess < 32768 else 0x1000)
    elif slot == 13:
        a = r6 >> 4 & 0xFF
        bad = any(fetch((a + i) & 0xFFFF) == 0x2000 for i in range((r7 >> 12) or 65536))
        leave = 0x1282 if bad else 0x127E
    elif slot == 14:
        record(1 << (r7 & 15))
        for address in range(0x331, 0x346):
            record(fetch(address))
        for i in range((r6 >> 8) or 65536):
            record(fetch(((r7 >> 4) + i) & 0xFFFF))
    else:
        raise ValueError('unknown overlay')
    send('exit', leave)
    return leave, out


def main():
    rnd, seen, runs = random.Random(1), set(), 0
    for slot in ENTRY:
        for _ in range(400):
            r6, r7 = rnd.randrange(65536), rnd.randrange(65536)
            if slot == 9 and r6 & 0xF0 == 0 and r6 & 0xF00 == 0:
                r6 |= 0x100                         # a zero count means 65536 passes
            if slot == 9 and rnd.random() < .4:
                r6 = r6 & 0xFF0F | (0 if r6 & 0xF00 else 0x10)
            if slot == 13 and r7 < 0x1000:
                r7 |= 0x1000
            if slot == 14:
                r6 = r6 & 0xFF | rnd.randrange(1, 12) << 8
            xm = {a: rnd.randrange(-0x2000, 0x2000) & 0xFFFF for a in range(0x400)}
            xm.update({r7: rnd.randrange(65536), r7 >> 12: rnd.randrange(0x2000)} if slot in (2, 9) else {})
            for i in range(16):
                xm[i] = rnd.randrange(65536)
            n, m = r6 >> 8 & 15, r6 >> 4 & 15
            if slot == 9 and m and r7 >> 12 not in (n, m) and rnd.random() < .3:
                distance = abs(signed(xm[m]) - signed(xm[n]))
                if distance < 32768:
                    xm[r7 >> 12] = distance  # exactly at the limit
            if slot == 13:
                for i in range(256 + 16):
                    xm[i] = 0x2000 if rnd.random() < .08 else 0x1000
            if slot == 14:
                for i in range(12):
                    xm[(r7 >> 4) + i] = rnd.randrange(65536)
            rd = [rnd.choice((0, 0x8000)) | rnd.randrange(1024) << 2 for _ in range(40)]
            if slot == 2:
                rd = [rnd.randrange(65536) for _ in rd]
            predicted, observed = [], []
            want = dict(xm)
            leave, out = expected(slot, r6, r7, want, rd, exchanges=predicted)
            pc, ram, log = run(slot, r6, r7, xm, rd, seen, exchanges=observed)
            got = [e for e in log if e[0] in ('write', 0xFF78)]
            assert (pc, got, xm) == (leave, out, want), 'entry %d R6=%04X R7=%04X' % (slot, r6, r7)
            assert predicted == observed, (slot, r6, r7)
            if pc == 0x1276:
                assert ram[11] == rd[0] & 0x3000
            if slot == 13:
                assert ram[8] == r7 & 0xFFF
            runs += 1
    # negative readings: ones' complement in, two's complement out
    assert all(signed(fix(0x8000 | (1023 - m) << 2)) == -4 * m for m in range(1024))
    print('%d runs, no difference; %d different instructions executed' % (runs, len(seen)))


if __name__ == '__main__':
    main()
