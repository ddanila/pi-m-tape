#!/usr/bin/env python3
"""Check PI-M against the 1978 command book and the 1983 Д3-28 example."""

from check_overlays import CONTROL, ENTRY, run
from check_s5 import instructions
from diagnose_overlays import execute, load_cases
from disasm import RUN, decode, mem
from export import load_blocks, punched, rows


def check_branches():
    # 1978 pp. 34–35, including the handwritten backward displacement.
    assert decode(0xEF20, 0, 0x1000)[3] == 0x1022
    assert decode(0xFFD2, 0, 0x82A)[3] == 0x7FE
    branches = 0
    for start, count in ENTRY.values():
        addresses = {a for a, *_ in instructions() if start <= a < start + count}
        for a in addresses:
            w = mem[a]
            if w >> 12 in (14, 15):
                pc = RUN + 2 * (a - start)
                dest = decode(w, 0, pc)[3]
                assert dest % 2 == 0 and start + (dest - RUN) // 2 in addresses
                branches += 1
    # Compare actual decisions with the four columns of the mask table.
    decisions = set()
    traces = [execute(case)['trace'] for case in load_cases()]
    for args in [(2, 2, 0x10, {0x10: 0x810}, []), (2, 2, 0x10, {0x10: 1}, []),
                 (1, 1, 0, {}, []), (7, 7, 0, {}, [0x8FF8, 0x8FF8]),
                 (9, 0x109, 0, {}, [0, 0x8FF8]), (9, 0x129, 0x3040, {2: 1}, [])]:
        extra = []
        run(*args, set(), trace=extra)
        traces.append(extra)
    for trace in traces:
        for e, after in zip(trace, trace[1:]):
            if e['kind'] != 'instruction' or e['word'] >> 12 < 14:
                continue
            w, pc, flag = e['word'], e['pc'], e['result']
            mask = w >> 8 & 15
            taken = bool(mask & (8, 4, 2, 1)[flag])
            assert after['pc'] == (decode(w, 0, pc)[3] if taken else pc + 2)
            assert after['result'] == flag
            decisions.add((e['tape_address'], taken))
    paths = {(a, take) for a, w, *_ in instructions() if w >> 12 >= 14
             for take in ([True] if w >> 8 & 15 == 15 else [False, True])}
    assert decisions == paths, paths - decisions
    print(f'{branches} branch sites checked against pp. 34–35')


def check_fraction():
    assert [mem[a] for a in range(0x90D, 0x911)] == [0x0DC1, 0xD0, 0x0D70, 0xD0]
    # Raw a, b, scale, quotient word, division П, final word. 8FF8 converts
    # to -4. The last case pins the current truncation hypothesis for -1/3.
    for a, b, scale, quotient, flag, product in (
            (8, 4, 0x4000, 0x4000, 2, 0x2000),
            (8, 0x8FF8, 0x8000, 0xC000, 1, 0x4000),
            (8, 0, 0x4000, 0, 0, 0),
            (8, 8, 0x4000, 0, 3, 0),
            (4, 0x8FF8, 0x4000, 0, 3, 0),
            (4, 8, 0x4000, 0, 3, 0),
            (0, 4, 0x4000, 0, 3, 0),
            (0, 0, 0x4000, 0, 3, 0),
            (12, 0x8FF8, 0x4000, 0xD556, 1, 0xEAAB)):
        trace, xm = [], {}
        run(7, 0x107, scale, xm, [a, b], set(), trace=trace)
        steps = {e['tape_address']: e for e in trace if e['kind'] == 'instruction'}
        assert (steps[0x90F]['registers'][13], steps[0x90F]['result']) == (quotient, flag)
        assert steps[0x911]['registers'][7] == scale
        assert steps[0x911]['registers'][13] == xm[1] == product
        assert steps[0x911]['result'] == (0 if not product else 1 if product >= 32768 else 2)
    # The book's fig. 4.3 writes to the first register. Swap only the
    # encoded register fields in memory to simulate that alternative.
    first_dest = {0x90D: 0x0DD1, 0x90E: 0x00C0, 0x90F: 0x0DD0, 0x910: 0x0070}
    for scale, scaled in ((0x2000, 0x1000), (0x4000, 0x2000)):
        for patch, expected in ((None, scaled), (first_dest, 0x0400)):
            xm = {}
            run(7, 0x107, scale, xm, [0x800, 0x400], set(), overrides=patch)
            assert xm == {1: expected}
    print('Q15: nine paired results and flags, first vs second destination')


def check_ports():
    # Pre-reads are structural, outside the logical sample stream.
    sites = set()
    for case in load_cases():
        trace = execute(case)['trace']
        for i, e in enumerate(trace):
            if e['kind'] == 'memory-write' and e['address'] >= 0xE000 and e['address'] != CONTROL:
                ins, pre = trace[i - 2:i]
                assert ins['word'] & 0xFF0F == 0x9500
                assert pre['kind'] == 'port-pre-read' and pre['address'] == e['address']
                assert 'value' not in pre and pre['result'] == e['result']
                sites.add(ins['tape_address'])
    assert sites == {0x856, 0x858, 0x85B, 0x85F, 0x863, 0x88A}
    print('Six direct stores with implied I/O reads (§2.4.2)')


def check_dac():
    # Стельмашенко, p. 31. Would a direct 12-bit slice distinguish
    # every setting passed to the resident? Check both paths of 08B0.
    words = set()
    for flag in (0, 0x800):
        for v in range(1024):
            _, _, log = run(2, 2, 0x10, {0x10: flag | v}, [], set())
            assert log == [('write', 0xBA, min(v << 10, 0x4000) if flag else v)]
            words.add(log[0][2])
    assert len(words) == 1040
    assert len({w & 0xFFF for w in words}) == 1027
    assert all(len({w >> offset & 0xFFF for w in words}) < len(words)
               for offset in range(5))
    print('BA: 1040 settings, no lossless contiguous 12-bit slice')


def check_modules():
    """1980, pp. 33–42. Direct, unbanked connections only."""
    # The С5-123 figure has eight code lines and a separate transport track.
    # A reversible single-byte code for a row would need <=256 symbols.
    patterns = {rows[i] for i in range(44, 1460) if punched(i)}
    assert len(patterns) == 379
    # Even within the load section, each data column has a pair of rows
    # identical except for that column. No fixed subset of eight suffices.
    loads = {int(rows[i].replace('.', '0'), 2) for i in range(70, 489) if punched(i)}
    for bit in range(16):
        assert any((w ^ (1 << bit)) in loads for w in loads)
    print(f'{len(patterns)} distinct punched patterns inside the markers, all 16 data columns needed')

    # A 2K board cannot distinguish addresses 0002 and 0802 on low
    # address lines alone. Use an actual overlay write to show the alias.
    words, origins = load_blocks()
    assert words[0x802] == 0x880 and origins[0x802] == 77
    xm = {}
    run(7, 0x217, 0, xm, [8, 4], set())
    assert xm == {2: 4}
    for size, collisions in ((2048, 16), (4096, 0)):
        mapped = {a % size: value for a, value in words.items()}
        assert len(mapped) == len(words)
        assert len(set(mapped) & set(range(16))) == collisions
        mapped.update(xm)
        assert mapped[0x802 % size] == (4 if size == 2048 else 0x880)
    print('Low 11-bit XM projection aliases all 16 result cells with the directory')

    # Stock ТВДС, book p. 93. Even a relocated 1K-word image
    # needs independent evidence for the location of each service.
    targets = {dest for _, _, _, dest in instructions() if dest and dest >= 0x1000}
    assert len(targets) == 10 and all(0x1000 <= t < 0x1800 for t in targets)
    assert targets.isdisjoint(range(0x6000, 0x6800))

    # С5-121, fig. 2.14: high-end numbering, ША11–14 = channel,
    # ША0–3 and ША6–10 = module. Try direct literal addressing.
    assert mem[0x8F5] == 0xE940 and mem[0x8FD] == 0xA904
    assert (0xE940 >> 1 & 15, 0xA904 >> 1 & 15) == (0, 2)
    assert (0xE940 & 0xF3E0) != (0xA904 & 0xF3E0)
    assert not 0xE000 <= 0xA904 <= 0xFFFF
    # 2048 clocks at 100 kHz in phase one alone exceed 10 ms.
    assert 0.010 < 2048 / 100000 < 0.100
    print('E940/A904 cannot directly select two channels of one С5-121')


def check_banks():
    # §§2.1.3–5. Byte addresses of RC and RD must equal the destinations
    # of the two auto-increment stores at 08F8.
    trace = []
    run(7, 0x107, 0x4000, {}, [8, 4], set(), trace=trace)
    saved = [e['address'] for e in trace if e['kind'] == 'memory-write']
    assert saved == [0x18, 0x1A]
    banks = [set(range(t * 32, (t + 1) * 32)) for t in range(8)]
    assert [t for t in range(8) if [32*t + 2*r for r in (12, 13)] == saved] == [0]

    # Reconstruct the article's byte-transfer algorithm for separate
    # loads. This is a feasibility test, not a PI-M film protocol.
    common = set(range(1, 8))
    for slot, (start, count) in sorted(ENTRY.items()):
        image = b''.join(mem[a].to_bytes(2, 'big') for a in range(start, start + count))
        occupied = set(range(RUN, RUN + len(image)))
        assert occupied <= set(range(256)) - banks[0]
        common &= {t for t, bank in enumerate(banks) if occupied.isdisjoint(bank)}
        assert occupied.isdisjoint(banks[7])
        ram = bytearray(256)
        # Task 7 R6 is a pointer stored in the same RAM as the loaded code.
        pointer = 7 * 32 + 2 * 6
        def transfer(code, data=0):
            if code in (0x90, 0xA0):
                ram[pointer + int(code == 0x90)] = data
                return
            address = int.from_bytes(ram[pointer:pointer+2], 'big')
            if code == 0xD0:
                ram[32*data:32*data+2] = address.to_bytes(2, 'big')
                return
            assert code in (0xB0, 0xC0) and address in occupied
            if code == 0xB0:
                ram[address] = data
            ram[pointer:pointer+2] = (address + 1).to_bytes(2, 'big')
            return ram[address]

        for operation in (0xB0, 0xC0, 0xD0):
            transfer(0x90, RUN & 255)
            transfer(0xA0, RUN >> 8)
            if operation == 0xB0:
                for byte in image:
                    transfer(operation, byte)
            elif operation == 0xC0:
                assert bytes(transfer(operation) for _ in image) == image
            else:
                transfer(operation, 0)
        assert int.from_bytes(ram[:2], 'big') == RUN
        assert ram[RUN:RUN+len(image)] == image
        print(f'{slot:2}: {RUN:04X}–{max(occupied):04X}, words in each task bank',
              [len(occupied & b)//2 for b in banks])
    assert common == {7}


if __name__ == '__main__':
    check_branches()
    check_fraction()
    check_ports()
    check_dac()
    check_modules()
    check_banks()
