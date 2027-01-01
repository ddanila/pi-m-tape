#!/usr/bin/env python3
"""Check hypotheses from the УСК-6 operating sequence against the PI-M words."""
from fractions import Fraction

from card import recorder_words
from check_overlays import ENTRY, run, signed
from check_reconstruction import command_pairs
from export import punched, rows, word


def tape_checks():
    data = [i for i in range(489, len(rows) - 1) if punched(i)]
    assert (len(data), data[0], data[-1]) == (583, 494, 1449)
    assert set(ENTRY) - {word(i) & 15 for i in data} == {2, 7, 14}
    steps = [word(i) for i in data if rows[i][:6] == '1111..']  # octal 74
    assert len(steps) == len(set(steps)) == 38
    # Conditional budget only. Neither serialization nor one item per step is known.
    assert 57 * 12 == len(steps) * 18
    assert 2 * len(steps) > 57
    assert len(steps) * 201 > 2**12
    print('583 post-load values, none can serve unchanged as R6 for slots 2, 7 or 14')


def windows():
    for step, first, last, a, b, codes in command_pairs():
        if step != '0351':
            continue
        assert (a, b, codes) == (0x343, 0, (0o40, 0o04, 0o10, 0o20))
        scale, lo, hi, selector = (word(i) for i in range(first + 1, last))
        assert scale == 0x4000 and selector & 15 == 13
        assert lo < hi and (hi - lo) % 2 == 0
        yield lo, hi


def compare(xm, reading, centre, half, dest):
    # Synthetic resident allocation. Inputs at 1, 2 and 3, marker at dest.
    xm.update({1: reading, 2: centre, 3: half})
    assert run(9, 0x0129, 0x3000 | dest, xm, [], set())[0] == 0x1000
    return xm[dest]


def check_bounds():
    pairs = list(windows())
    assert pairs == [(1, 501), (1, 1901)] + [(1000, 6000)] * 4 + [(1000, 1100)]
    # For symmetric limits, signed deviation in percent is 100*(x-centre)/half.
    # Test every integer in each distinct window and both immediate neighbors.
    trials = 0
    for lo, hi in sorted(set(pairs)):
        centre, half = (hi + lo) // 2, (hi - lo) // 2
        for x in range(lo - 1, hi + 2):
            pct = Fraction(100 * (x - centre), half)
            mark = compare({}, x, centre, half, 0x40)
            assert (abs(pct) <= 100) == (lo <= x <= hi)
            assert mark == (0x1000 if lo <= x <= hi else 0x2000)
            trials += 1
        print(f'{lo}..{hi}: centre {centre}, half width {half}')
    print(f'{trials} comparisons against hypothetical step 351 bounds')
    return pairs


def check_ratio():
    # Use raw multiples of four, including negative values in the tape's format.
    def ratio(a, b, scale):
        raw = b if b >= 0 else b + 0x8FFC
        xm = {}
        run(7, 0x107, scale, xm, [a, raw], set())
        return signed(xm[1])

    # Slot 7 takes two samples. Give it the best case of an already
    # centred second sample and a first sample equal to half the tolerance.
    for scale in (100, 0x4000):
        for delta in (-104, -100, 0, 100, 104):
            assert ratio(100, delta, scale) == 0
    # The divide overflow is real but transient. Compare exact endpoint with zero.
    for b, flag in [(0, 0), (100, 3)]:
        trace = []
        run(7, 0x107, 100, {}, [100, b], set(), trace=trace)
        codes = {e['tape_address']: e['result'] for e in trace if e['kind'] == 'instruction'}
        assert (codes[0x90F], codes[0x911]) == (flag, 0)
    assert [ratio(100, d, 100) for d in (-52, 52)] == [-52, 51]
    # Rescaling can avoid overflow. Q15 truncation still matters.
    assert [ratio(200, d, 200) for d in (-100, 0, 100)] == [-100, 0, 100]
    assert ratio(200, 104, 200) == 103
    print('Slot 7 loses both ±100% endpoints with a half-width denominator')


def check_search(pairs):
    # Hypothetical caller: hold seven verdicts in consecutive XM cells.
    # Test every subset, including simultaneous faults. No host code is loaded.
    count = len(pairs)
    for failures in range(1 << count):
        xm = {}
        for i, (lo, hi) in enumerate(pairs):
            x = hi + ((failures >> i) & 1)
            compare(xm, x, (lo + hi) // 2, (hi - lo) // 2, 0x40 + i)
        pc, regs, log = run(13, 0x040D, count << 12 | 0x123, xm, [], set())
        assert not log and regs[8] == 0x123
        if failures:
            first = (failures & -failures).bit_length() - 1
            assert pc == 0x1282 and regs[10] == 0x41 + first
            assert regs[9] == count - first
            # A second search after the first failure is possible if the
            # host supplies a new nonempty window. Zero wraps on this CPU.
            left = regs[9] - 1
            if left:
                pc, rest, _ = run(13, regs[10] << 4 | 13, left << 12 | 0x123, xm, [], set())
                later = failures >> (first + 1)
                assert pc == (0x1282 if later else 0x127E)
                if later:
                    assert rest[10] == regs[10] + (later & -later).bit_length()
        else:
            assert pc == 0x127E and regs[10] == 0x40 + count and regs[9] == 0
            # Simulate the operator requesting a punch only after completion.
            # No formatting: show what the actual marks would produce directly.
            _, _, log = run(14, count << 8 | 14, 0x0401, xm, [], set())
            assert list(recorder_words(log))[22:] == [0] * count
    print('128 verdict sets checked, including the first and next failures')


if __name__ == '__main__':
    tape_checks()
    check_search(check_bounds())
    check_ratio()
