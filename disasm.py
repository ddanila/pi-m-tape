#!/usr/bin/env python3
"""Disassemble memory.txt as Электроника С5 code into listing.txt.

Instruction set: «Микро-ЭВМ семейства "Электроника С5". Инструкция по
программированию», 1979, sections 2.2-2.6. Page numbers in comments are its own.
"""
mem = {}
for line in open('memory.txt'):
    a, ws = line.split(':')
    for i, x in enumerate(ws.split()):
        if x != '----':
            mem[int(a, 16) + i] = int(x, 16)
BLOCKS = {mem[0x800 + i]: (i // 2, mem[0x801 + i]) for i in range(0, 32, 2) if mem[0x800 + i]}
RUN = 0x20                               # byte address where a block runs; see README
BINARY = {1: ('С', '+'), 2: ('В', '-'), 4: ('СЛ', '|'), 5: ('УЛ', '&'), 6: ('СМ', '^'), 10: ('ПЛ', '>>'), 11: ('ЛЛ', '<<')}
reg = lambda n: 'PC' if n == 0 else 'R%d' % n


def condition(mask):                     # p. 28: result 0 zero, 1 negative, 2 positive, 3 overflow
    names = {0xF: '', 0x8: 'if zero', 0x7: 'if not zero', 0x4: 'if negative', 0x2: 'if positive',
             0xA: 'if zero or positive', 0xC: 'if zero or negative', 0x1: 'if overflow'}
    return names.get(mask, 'if result in mask %X' % mask)


def decode(w, nxt, addr):
    """Return (words used, mnemonic, meaning, jump target)."""
    op, mod, r1, r2 = w >> 12, w >> 8 & 15, w >> 4 & 15, w & 15
    if op >= 14:                         # p. 27-29
        target = addr + 2 + (w & 255) - (256 if op == 15 else 0)
        return 1, 'ПВ' if op == 14 else 'ПН', 'goto %04X %s' % (target, condition(mod)), target
    if op == 0:                          # p. 29-35
        a = reg(r1)
        if mod in (2, 3, 4):
            return 1, {2: 'АП', 3: 'ЛЛН', 4: 'ЛПН'}[mod], '%s %s= %d%s' % (
                a, '<<' if mod == 3 else '>>', r2, ' (arithmetic)' if mod == 2 else ''), None
        if mod == 6:
            steps = [s for bit, s in ((8, '%s = 0'), (4, '%s = ~%s'), (2, '%s += 1'), (1, '%s -= 1')) if r2 & bit]
            return 1, 'РОР', '; '.join(s.replace('%s', a) for s in steps) or 'set flags from ' + a, None
        if mod == 13 and r2 in (0, 1) and nxt & 0xFF0F == 0:
            b = reg(nxt >> 4 & 15)
            return 2, 'ФСТ', '%s = %s %s %s (fraction)' % (b, b, '*/'[r2], a), None
        if mod == 15 and r1 == 0 and r2 in (0, 2, 4):
            return 1, 'СТ', {0: 'halt', 2: 'enable interrupts', 4: 'disable interrupts'}[r2], None
        if w == 0:
            return 1, '-', 'zero word', None
        raise ValueError('%04X' % w)
    byte, ind, m = mod >> 3, mod >> 2 & 1, mod & 3   # p. 17-23
    size = 2 if m >= 2 or (m == 1 and r2 == 0) else 1
    if m == 0:
        src = reg(r2)
    elif m == 1:
        src = '#%04X' % nxt if r2 == 0 else '[%s++]' % reg(r2)
    else:
        src = '[%s + %04X]' % (reg(r2), nxt)
    if ind:
        src = '[%04X]' % nxt if m == 1 and r2 == 0 else '[%s]' % src
    if byte and mod != 8:
        src = 'byte ' + src
    a = reg(r1)
    if op in BINARY:
        name, sign = BINARY[op]
        return size, name, ('%s = %s %s %s' % (src, a, sign, src) if m == 2 and op < 7 else '%s = %s %s %s' % (a, a, sign, src)), None
    if op == 3:
        return size, 'СР', 'compare %s with %s' % (a, src), None
    if op == 7:
        return size, 'ПЕ', '%s = number of lowest 1 bit in %s' % (a, src), None
    if op == 8:
        if r1 == 0:
            return size, 'ВБ', 'goto ' + src.lstrip('#'), nxt if src[0] == '#' else None
        return size, 'ВБ', '%s = %s' % (a, src), None
    if op == 9:
        return size, 'ГР', '%s = %s' % (src, a), None
    if op == 12:
        return size, 'ПП', 'call %s, return address in %s' % (src.lstrip('#'), a), nxt if src[0] == '#' else None
    return size, 'Ц', '%s += %d; goto %s if not zero' % (a, 1 if byte and mod != 8 else 2, src.lstrip('#')), None


def main():
    out, words, outside = [], 0, {}
    for base in sorted(BLOCKS):
        slot, n = BLOCKS[base]
        lines, targets, p = {}, set(), 0
        while p < n:
            addr = RUN + 2 * p
            size, name, text, target = decode(mem[base + p], mem.get(base + p + 1, 0), addr)
            code = ' '.join('%04X' % mem[base + p + i] for i in range(size))
            lines[addr] = (base + p, code, name, text)
            if target is not None:
                targets.add(target)
            p += size
        assert p == n, 'instruction crosses the end of block %04X' % base
        words += n
        for t in targets:
            if RUN <= t < RUN + 2 * n:
                assert t in lines, 'target %04X is inside an instruction' % t
            else:
                outside.setdefault(t, set()).add(base)
        out.append('\n; ---- block %04X, table entry %d, %d words ----' % (base, slot, n))
        for addr, (tape, code, name, text) in lines.items():
            out.append('%s %04X  %04X  %-9s  %-4s %s' % ('>' if addr in targets else ' ', addr, tape, code, name, text))
    head = ['; Электроника С5 code from the PI-M tape.',
            '; Columns: run address (bytes), load address (words), code, manual mnemonic, meaning.',
            '; > marks a jump or call target. PC = register 0. Values are hex, register numbers decimal.',
            '; Outside addresses used: ' + ', '.join('%04X' % t for t in sorted(outside))]
    open('listing.txt', 'w').write('\n'.join(head + out) + '\n')
    print('%d words decoded, %d blocks, no invalid codes, all local targets on instructions' % (words, len(BLOCKS)))
    print(head[3][2:])


if __name__ == '__main__':
    main()
