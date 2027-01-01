#!/usr/bin/env python3
"""Test the УСК-6 card hypothesis against actual overlay execution and synthetic inputs."""
from card import columns, from_trace, recorder_words
from check_overlays import run
from check_reconstruction import command_pairs
from diagnose_overlays import execute, load_cases


def record(xm, count, number=0, start=0x346):
    pc, _, log = run(14, count << 8 | 14, start << 4 | number, xm, [], set())
    assert pc == 0x1000
    return list(recorder_words(log))


def check_stream():
    assert list(columns([0xE000, 0xA001, 0xA038, 0xA100, 0xE800])) == [0, 0x939]
    for bad in ([0xA000], [0xA009, 0xE000], [0xA008, 0xA001, 0xE000],
                [0xA001, 0xA002, 0xE000], [0xA020], [0xE001]):
        try:
            list(columns(bad))
        except ValueError:
            continue
        raise AssertionError(bad)
    case = next(c for c in load_cases() if c['name'] == 'record-results')
    trace = execute(case)['trace']
    for incomplete in (trace[:-1], trace[1:]):
        try:
            from_trace(incomplete)
        except ValueError:
            continue
        raise AssertionError('accepted truncated trace')
    values, addresses = from_trace(trace)
    assert values == [4, 0x123, 0x456] + [0]*19 + [0x789, 0xABC]
    assert addresses == [None] + list(range(0x331, 0x346)) + [4, 5]
    for base in range(0, 4096, 58):
        payload = list(range(base, min(base + 58, 4096)))
        xm = {0x346 + i: w | ((w % 16) << 12) for i, w in enumerate(payload)}
        assert record(xm, len(payload))[22:] == payload
    print('All 4096 masks round-trip through BB, including blank and multi-punch columns')


def check_layout():
    pairs = list(command_pairs())
    [(step, first, last, r6, r7, between)] = [p for p in pairs if p[3] & 15 == 1]
    assert (step, first, last, r6, r7, between) == ('setup', 515, 516, 0xF801, 0x331, ())
    assert not any(p[3] & 15 == 14 for p in pairs)
    for digit in range(16):
        assert record({}, 1, digit)[0] == (1 << digit) & 0xFFF

    # Synthetic operator input. The leader does not supply these five readings.
    xm = {}
    digits = [1 << i for i in (0, 2, 4, 6, 9)]
    run(1, r6, r7, xm, digits, set())
    assert xm == dict(enumerate(digits, 0x331))
    for a in range(0x336, 0x380):
        xm[a] = a
    full = record(xm, 58, 3)
    assert full == [8] + digits + list(range(0x336, 0x380))
    trace = []
    run(14, 0x3A0E, 0x3463, xm, [], set(), trace=trace)
    assert from_trace(trace) == (full, [None] + list(range(0x331, 0x380)))
    assert len(full) == 80 and full[22] == 0x346 and full[23] == 0x347
    assert record(xm, 57, 3, 0x347) == full[:22] + full[23:]
    # A non-contiguous source works equally well.
    xm.update({i: xm[0x346 + i] for i in range(58)})
    assert record(xm, 58, 3, 0) == full
    print('Setup maps to columns 2–6. Variable counts 57/58 emit 79/80 columns')

    # Candidate row-12 mapping, tested with two deliberately selected addresses.
    for col, address in [(8, 0x337), (15, 0x33E)]:
        run(2, 0x82, address, xm, [0x1000], set())
        assert record(xm, 58, 3) == full
        run(2, 0x82, address, xm, [0], set())
        changed = record(xm, 58, 3)
        assert [(i, a ^ b) for i, (a, b) in enumerate(zip(full, changed), 1) if a != b] == [(col, 0x800)]
        xm[address] = address
    xm = {1: 5, 2: 8, 3: 3, 4: 2}
    for r7 in (0x3346, 0x4347):
        run(9, 0x219, r7, xm, [], set())
    assert (xm[0x346], xm[0x347]) == (0x1000, 0x2000)
    assert record(xm, 2)[22:] == [0, 0]
    print('Slot 2 can mark bit 11 at either candidate flag column. Slot 9 verdicts project to blanks')


if __name__ == '__main__':
    check_stream()
    check_layout()
