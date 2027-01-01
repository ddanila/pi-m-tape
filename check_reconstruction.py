#!/usr/bin/env python3
"""Check PI-M dispatch and data-flow hypotheses against the actual punched words."""

from collections import Counter

from check_overlays import ENTRY, expected, mem, run
from diagnose_overlays import load_cases
from disasm import RUN, decode
from export import load_blocks, punched, rows, word


def command_pairs():
    """Pair 51 and 52 in order within one step, retaining intervening codes."""
    step, pending = 'setup', None
    for row in range(494, len(rows) - 1):
        if not punched(row):
            continue
        code = int(rows[row][:6].replace('.', '0'), 2)
        if code == 0o74:
            assert pending is None, row
            step = f'{word(row):04X}'
        elif code == 0o51:
            assert pending is None, row
            pending, between = row, []
        elif code == 0o52:
            assert pending is not None, row
            yield step, pending, row, word(pending), word(row), tuple(between)
            pending = None
        elif pending is not None:
            between.append(code)
    assert pending is None


def recorder_words(log):
    """Undo BB's sparse three-bit groups, closing each word at the E tag."""
    value = 0
    for event in log:
        if event[0] != 'write':
            continue
        _, device, item = event
        assert device == 0xBB and item >> 12 in (0xA, 0xE)
        value |= item & 0xFFF
        if item >> 12 == 0xE:
            yield value
            value = 0
    assert value == 0


def check_dispatch():
    pairs = list(command_pairs())
    counts = Counter((a, b) for _, _, _, a, b, _ in pairs)
    for (a, b), count in sorted(counts.items()):
        slot = a & 15
        print(f'{a:04X} {b:04X} x {count:2}: slot {slot:2} '
              + (f'block {ENTRY[slot][0]:04X}' if slot in ENTRY else 'empty'))
    candidates = [pair for pair in pairs if pair[3] & 15 in ENTRY]
    assert len(pairs) == 53
    assert Counter(p[-1] for p in pairs) == {
        (): 31, (0o20,): 11, (0o40, 0o04, 0o10, 0o20): 7, (0o14, 0o21): 4}
    assert sum(step != 'setup' for step, *_ in pairs) == 49
    assert candidates == [('setup', 515, 516, 0xF801, 0x0331, ())]
    _, _, _, r6, r7, _ = candidates[0]

    # Reuse XM across overlays. Only the first command is from the tape.
    inputs = [0x1001, 0x2008, 0x4040, 0x8200, 0xFFFF]
    xm = {}
    pc, regs, _ = run(r6 & 15, r6, r7, xm, inputs, set())
    assert pc == 0x1000 and regs[7] == 0x336
    assert xm == dict(enumerate(inputs, 0x331))
    xm[0x345], xm[0x346] = 0xABC, 0xDEF
    pc, _, log = run(14, 0x010E, 0x3462, xm, [], set())
    # Marker, five inputs, fifteen empty cells, last fixed word, one extra.
    assert pc == 0x1000
    assert list(recorder_words(log)) == [4, 1, 8, 0x40, 0x200, 0xFFF] + [0] * 15 + [0xABC, 0xDEF]
    print('Setup rows 515-516: overlay 1 -> XM 0331-0335 -> overlay 14 (low 12 bits)')


def check_setting():
    # Reuse the status cell as a setting. Bit 11 selects the scaled path.
    for status, value in ((0x1000, 3), (0, 0xC00), (0x2000, 0xC00), (0x3000, 0xC00)):
        xm = {0x10: 3}
        pc, regs, _ = run(2, 0x82, 0x10, xm, [status], set())
        assert (pc, regs[11]) == (0x1276, status)
        pc, _, log = run(2, 2, 0x10, xm, [], set())
        assert pc == 0x1000 and log == [('write', 0xBA, value)]
    print('Overlay 2: reusing the status cell changes 0003 to scaled output 0C00 on mismatch')


def check_measurements():
    # Synthetic difference -> limit check -> failure search. Only XM persists.
    for limit, mark, exit_pc in ((0x40, 0x1000, 0x127E), (0x3F, 0x2000, 0x1282)):
        xm = {2: 0x40, 3: limit}
        assert run(7, 0x0117, 0, xm, [0x100, 0x80], set())[0] == 0x1000
        assert xm[1] == 0x80
        assert run(9, 0x0129, 0x3040, xm, [], set())[0] == 0x1000
        assert xm[0x40] == mark
        pc, regs, _ = run(13, 0x040D, 0x1123, xm, [], set())
        assert (pc, regs[8]) == (exit_pc, 0x123)
        # Even if the host selects this mark for recording, its high nibble
        # never reaches BB. Both verdicts produce the same last word.
        pc, _, log = run(14, 0x010E, 0x0402, xm, [], set())
        assert pc == 0x1000 and list(recorder_words(log))[-1] == 0
    print('Overlays 7 -> 9 -> 13: equality passes, one unit over fails')


def check_boundaries():
    # Two synthetic Q15 ratios, +1/2 and -1/2, scaled by -1.
    xm = {3: 0}
    for cell, sample in ((1, 4), (2, 0x8FF8)):
        run(7, cell << 8 | 7, 0x8000, xm, [8, sample], set())
    assert (xm[1], xm[2]) == (0xC000, 0x4000)
    for m, n, limit, mark in (
            (xm[2], xm[1], 0, 0x1000),  # positive overflow at 0952
            (xm[1], xm[2], 0, 0x1000),  # negation of -32768
            (0x4000, 0xC001, 0, 0x2000),
            (0x7FFF, 0, 0xFFFF, 0x1000),  # overflow at 095D
            (0x8000, 1, 0, 0x1000)):
        cells = {2: m, 1: n, 3: limit}
        model = cells.copy()
        expected(9, 0x129, 0x3040, model, [])
        run(9, 0x129, 0x3040, cells, [], set())
        assert cells == model and cells[0x40] == mark
        assert run(13, 0x40D, 0x1000, cells, [], set())[0] == (
            0x127E if mark == 0x1000 else 0x1282)
    print('Signed limit boundaries including overflow at both subtractions')

    # Start at 0040. A failure at 003F is the very last possible read.
    for cells, exit_pc in (({}, 0x127E), ({0x3F: 0x2000}, 0x1282)):
        assert expected(13, 0x40D, 0, cells, [])[0] == exit_pc
        pc, regs, _ = run(13, 0x40D, 0, cells, [], set(), limit=600000)
        assert (pc, regs[10], regs[9]) == (exit_pc, 0x40, int(bool(cells)))

    # Stop the longer I/O loops after observing the first wrap.
    for slot, r7, branch, counter in ((9, 0x331, 0x940, 13), (14, 0x3462, 0x83D, 9)):
        trace = []
        try:
            run(slot, slot, r7, {}, range(500), set(), trace=trace, limit=5000)
        except RuntimeError as err:
            assert str(err) == 'no exit'
        else:
            raise AssertionError('zero count exited early')
        counts = [e['registers'][counter] for e in trace if e.get('tape_address') == branch]
        if slot == 14:
            assert counts[:21] == list(range(20, -1, -1))
            counts = counts[21:]
        assert counts[:2] == [0xFFFF, 0xFFFE]
    print('Zero counts: full search and first two sample and recorder decrements')


def check_shift():
    # Place a sentinel just outside each nonempty window. Even a zero
    # shifted count reaches it before the decrement loop can wrap around.
    assert mem[0x977] == 0x049C
    matches = []
    for shift in range(16):
        for count in range(1, 16):
            xm = {0x10 + count: 0x2000}
            events = []
            pc, _, _ = run(13, 0x010D, count << 12, xm, [], set(),
                           overrides={0x977: 0x0490 | shift}, exchanges=events)
            reads = [e['address'] for e in events if e['kind'] == 'xm-read']
            if pc != 0x127E or reads != list(range(0x10, 0x10 + count)):
                break
        else:
            matches.append(shift)
    assert matches == [12]
    print('Row 472: only shift 12 fits all 15 nonzero window lengths under the model')


def check_placement():
    """Try every common base above the registers in the 128-word RAM model."""
    cases = load_cases()
    operands = {}
    starts = set()
    for slot, (base, length) in ENTRY.items():
        offset = 0
        while offset < length:
            address = base + offset
            w, nxt = mem[address], mem.get(address + 1, 0)
            size, _, _, target = decode(w, nxt, RUN + 2 * offset)
            if slot == 14:
                starts.add(2 * offset)
            if w >> 12 == 12 and target is not None and target < 256:
                assert slot == 14
                operands[address + 1] = target
            offset += size
    assert operands == {0x826: 0x5E, 0x82C: 0x4A, 0x832: 0x4A, 0x83A: 0x5E}

    def observe(case, start=None, patches=None):
        xm = {int(k, 16): int(v, 16) for k, v in case['xm'].items()}
        events = []
        args = (case['slot'], int(case['r6'], 16), int(case['r7'], 16), xm,
                [int(v, 16) for v in case['readings']])
        if start is None:
            expected(*args, exchanges=events)
        else:
            run(*args, set(), run_base=start, overrides=patches, exchanges=events, limit=10000)
        return events, xm

    last = 256 - 2 * max(length for _, length in ENTRY.values())
    placements = range(32, last + 1, 2)
    aligned = [b for b in placements if all(t - b in starts for t in operands.values())]
    matches = set(aligned)
    for case in cases:
        reference = observe(case)
        for start in placements:
            patches = {}
            if case['slot'] == 14:
                if start in aligned:
                    try:
                        actual = observe(case, start, {})
                    except RuntimeError:  # wrong entry may loop instead of returning
                        actual = None
                    if actual != reference:
                        matches.discard(start)
                patches = {a: t + start - RUN for a, t in operands.items()}
            assert observe(case, start, patches) == reference, (case['name'], start)
    assert matches == {RUN}, matches
    print(f'{len(placements)} common bases, {len(aligned)} aligned, only {RUN:04X} '
          'reproduces the unmodified recorder exchanges')


if __name__ == '__main__':
    memory, origins = load_blocks()
    assert memory == mem and origins[0x977] == 472
    check_placement()
    check_dispatch()
    check_setting()
    check_measurements()
    check_boundaries()
    check_shift()
