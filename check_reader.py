#!/usr/bin/env python3
"""Compare the scanned command stream and actual overlays with historical designs."""
from collections import Counter
from pathlib import Path
import re

from check_overlays import run, signed
from check_usk6 import compare, windows
from export import punched, rows, word


def record(i):
    return int(rows[i][:6].replace('.', '0'), 2), word(i)


def steps():
    bodies = {}
    starts = []
    for i in range(547, 1460):
        if not punched(i):
            continue
        code, value = record(i)
        if code == 0o74:
            starts.append(i)
            label = int(f'{value:04X}', 10)  # Reject non-decimal nibbles.
            assert label not in bodies
            bodies[label] = []
        else:
            bodies[label].append((code, value))
    assert list(bodies) == [*range(10, 271, 10), 351, *range(400, 491, 10)]
    return bodies, starts


def snapshots(body, triggers):
    bank = {}
    for code, value in body:
        bank[code] = value
        if code in triggers:
            yield tuple(sorted(bank.items()))
    yield tuple(sorted(bank.items()))


def selectors(bodies):
    codes = {c for body in bodies.values() for c, v in body}
    assert len(codes) == 19
    assert all(len(set(body)) > len(dict(body)) for body in bodies.values())

    def distinct(*triggers):
        return len({tuple(snapshots(body, triggers)) for body in bodies.values()})

    assert len({tuple(body) for body in bodies.values()}) == 28
    assert distinct() == 20 and distinct(0o52) == 27
    assert [c for c in codes if distinct(c) == 28] == [0o02]
    assert {c for c in codes if distinct(0o52, c) == 28} == {0o02, 0o44}
    assert bodies[70][1:] == bodies[160]
    assert list(snapshots(bodies[70], [0o52])) == list(snapshots(bodies[160], [0o52]))
    print('28 distinct bodies, 20 final banks, 27 with 52 snapshots, 28 with 02 snapshots')


def boundaries(bodies):
    first = Counter(body[0] for body in bodies.values())
    assert first == {(2, 0x1028): 33, (0, 0x820): 3, (0o44, 0x100): 1, (2, 0x1008): 1}
    ends = {(0, 0x20), (0o44, 1)}
    for label, body in bodies.items():
        assert body[-1] == ((0o44, 1) if label <= 30 else (0, 0x20))
        assert not ends.intersection(body[:-1])
        assert body[1:].count((2, 0x1028)) == (6 if label == 351 else 0)
    assert not ends.intersection(record(i) for i in range(494, 547) if punched(i))
    assert [k for k, body in bodies.items() if not body[0][1] & 0x20] == [160, 430]
    print('38 unique end positions, 36 initial words with bit 5, six internal 02:1028')


def subgroups(body):
    # Split on every 52, independently of the 45 and 20 sequences.
    cuts = [i + 1 for i, (c, _) in enumerate(body) if c == 0o52]
    assert cuts == list(range(11, 78, 11))
    assert body[cuts[-1]:] == [(0, 0x20)]
    groups = list(snapshots(body, [0o52]))[:-1]
    assert len(groups) == 7
    for i, (state, bounds) in enumerate(zip(groups, windows()), 1):
        segment = body[11*(i-1):11*i]
        assert [code for code, _ in segment] == [
            2, 0o45, 2, 0o50, 2, 0o51, 0o40, 0o04, 0o10, 0o20, 0o52]
        bank = dict(state)
        assert bank[0o45] == i << 8 and bank[0o20] == 0x0FFD - (i - 1) * 0x110
        assert (bank[0o04], bank[0o10]) == bounds
        assert (bank[0o51], bank[0o52]) == (0x0343, 0)
    assert len(list(windows())) == 7
    print('0351 has seven 52 snapshots under one label, 45 rises by 0100, 20 falls by 0110')


def arithmetic():
    def raw(x):
        assert -4092 <= x <= 4092 and x % 4 == 0
        return x if x >= 0 else 0x8FFC + x

    def difference(x, y, mode=0x117):
        xm, events = {}, []
        run(7, mode, 0x4000, xm, [raw(x), raw(y)], set(), exchanges=events)
        assert [(e['kind'], e['address']) for e in events] == [
            ('device-read', 0xE940), ('device-command', 0xA904),
            ('device-wait', 0xA904), ('device-read', 0xE940),
            ('xm-write', 1), ('exit', 0x1000)]
        return signed(xm[1])

    for x in range(-4000, 4001, 4):
        for offset in (-80, 0, 80):
            assert difference(x + offset, 40 + offset) == x - 40
            assert difference(x + offset, 44 + offset) == x - 44
    assert difference(80, 40, 0x107) != difference(160, 120, 0x107)
    pairs = set(windows())
    assert len(pairs) == 4
    for lo, hi in pairs:
        centre, half = (hi + lo) // 2, (hi - lo) // 2
        for x in (lo - 1, lo, lo + 1, hi - 1, hi, hi + 1):
            good = compare({}, x, centre, half, 0x40) == 0x1000
            strict = x - lo > 0 and hi - x > 0
            assert (good != strict) == (x in (lo, hi))
            assert good == (lo <= x <= hi)
    # A single failed marker defeats this search even with two successes.
    assert run(13, 0x040D, 0x3000, {64: 0x1000, 65: 0x2000, 66: 0x1000},
               [], set())[0] == 0x1282
    print('12006 difference trials, 8 endpoint disagreements, search is not majority voting')


def framing(starts):
    text = Path('references/rum1970/control.md').read_text(encoding='utf-8')
    frame = re.findall(r'^\| (\d+) \| ([01]{8}) \|', text, re.M)
    assert [int(n) for n, bits in frame] == list(range(1, 16))
    tracks = {int(n): bits for n, bits in frame}
    assert all(tracks[n].count('1') % 2 for n in [*range(3, 13), 14])

    def data(n, width=6):
        return int(tracks[n][1:1+width][::-1], 2)

    assert [data(n) for n in range(3, 11)] == [4, 3, 10, 40, 31, 25, 2, 1]
    assert tracks[13] == '11011101' and tracks[14] == '11100000'
    assert data(1) + 64 * data(2) == 9 and data(9, 5) == 2
    assert data(11, 5) + 32 * data(12, 5) == 222
    assert tracks[15] == '01010001'
    pattern = ''.join(bits[0] for bits in tracks.values()).replace('0', '.')
    assert pattern == '..111111111111.'
    for column in zip(*rows[494:1460]):
        stream = ''.join(column)
        assert pattern not in stream and pattern[::-1] not in stream
    assert [i for i in range(starts[27], starts[28]) if record(i)[0] == 0o52] == list(
        range(1146, 1231, 14))
    assert {i % 15 for i in starts} == set(range(15))
    assert [b-a for a, b in zip(starts, starts[1:]) if (b-a) % 15 == 0] == [30]
    print('Frame 9 decoded, no continuation track in either direction, all 15 step phases')


if __name__ == '__main__':
    bodies, starts = steps()
    selectors(bodies)
    boundaries(bodies)
    subgroups(bodies[351])
    arithmetic()
    framing(starts)
