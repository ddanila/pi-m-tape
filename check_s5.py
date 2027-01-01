#!/usr/bin/env python3
"""Compare the recovered overlays with the С5-12 factory description.

Addresses in memory.txt count words. CPU, ROM and port addresses count bytes.
See references/HARDWARE.md for the two address straps and the test assumptions.
"""
from check_overlays import EXITS, run
from disasm import BLOCKS, CALLS, RUN, decode, mem
from export import load_blocks


def instructions():
    for start, (_, size) in BLOCKS.items():
        end = start + size
        pc = RUN
        while start < end:
            word, operand = mem[start], mem.get(start + 1, 0)
            n, _, _, target = decode(word, operand, pc)
            yield start, word, operand, target
            start += n
            pc += 2 * n


def check_map():
    words, rows = load_blocks()
    assert words == mem
    targets, ports = set(), []
    for address, w, arg, target in instructions():
        if target is not None and target >= 0x1000:
            targets.add(target)
        # Direct word load/store through a literal address. Excludes R3
        # selectors, R4's unknown cell, and e.g. the comparison with #1000.
        if w & 0xFF0F in (0x8500, 0x9500) and arg >= 0xE000:
            ports.append((address, 'R' if w >> 12 == 8 else 'W', arg))
    assert sorted(ports) == [
        (0x856, 'W', 0xEFFE), (0x858, 'W', 0xEFE6), (0x85B, 'W', 0xEFE4),
        (0x85F, 'W', 0xEFE2), (0x863, 'W', 0xEFE0), (0x865, 'R', 0xEFE6),
        (0x88A, 'W', 0xFF78), (0x928, 'R', 0xEF7C), (0x941, 'R', 0xEF7C)]
    for _, _, port in ports:
        assert port >> 13 == 7 and not port & 1
        assert (port >> 10) & 3 == 3  # ША4,5 = 11 (MSB first)
    assert targets == set(EXITS) | {t for t, _ in CALLS.values()}
    assert len(targets) == 10
    print('Type 1   DS1/2 index   Type 2   Zone 1 alias (XM word, row, data)')
    for pc in sorted(targets):
        assert 0x1000 <= pc <= 0x17FE and pc % 2 == 0
        index = (pc - 0x1000) // 2
        xm = pc // 2
        print(f'{pc:04X}     {index:03X}           {0x7000 + 2*index:04X}     '
              f'{xm:04X}  {rows[xm]:4}  {mem[xm]:04X}')
    # Try a fixed mapping of XM indices to one unbanked С5-125.
    assert len(words) == 350 and max(words) == 0x987
    assert RUN + 2 * max(n for _, n in BLOCKS.values()) == 0xD4
    for zone in range(4):
        base = 0x2000 * zone
        addresses = {base + 2 * x for x in words}
        assert max(addresses) < base + 0x2000
        collisions = {a for a in addresses if 0x1000 <= a <= 0x1FFE}
        assert len(collisions) == (350 if zone == 0 else 0)
        assert (targets & addresses) == (targets if zone == 0 else set())
    print('9 direct I/O sites, 10 low-ROM targets, 350 type-1 zone-1 collisions')


def check_selector():
    for mask in range(32):
        events = []
        run(1, (mask << 11) | 1, 0x331, {}, range(5), set(), exchanges=events)
        actual = [e['value'] for e in events if e['address'] == 0xFF78]
        assert actual == [v for bit, v in zip((16, 8, 4, 2, 1),
                                             (0x7F, 0xBF, 0xDF, 0xEF, 0xF7))
                          if bit & mask]
    print('ЦВых1: all 32 input selections')


def check_samples():
    # Poll words, not electrical levels. Other seven lines can all change.
    for values in ([0, 0x20, 0], [0xFF, 0xDF, 1, 2, 0x21, 0x20, 0xDF]):
        pending, events, xm = iter(values), [], {}
        pc, _, _ = run(9, 0x209, 0x331, xm, [1, 2, 3, 4], set(),
                       port_read=lambda a: next(pending), exchanges=events)
        assert pc == 0x1000 and not list(pending)
        assert xm == {0x331: 2, 0x332: 4}
        assert [e['value'] for e in events if e['kind'] == 'memory-read'] == values

    # No final re-arm. Stuck high blocks first reading, stuck low
    # permits one pair and then blocks the second sample.
    for level, expected in [(0x20, {}), (0, {0x331: 2})]:
        xm = {}
        try:
            run(9, 0x209, 0x331, xm, [1, 2, 3, 4], set(), limit=200,
                port_read=lambda a: level)
        except RuntimeError as err:
            assert str(err) == 'no exit' and xm == expected
        else:
            raise AssertionError('stuck level did not block')
    print('ЦВХ3: immediate, noisy and both stuck-level cases')


def check_timer():
    # One marker, 21 zero words and one extra zero. Only the marker
    # requires two three-bit groups. Each record also gets a pause.
    for samples in ((1,), (0, 0, 0, 8)):
        events = []
        pending = iter(samples * 47)
        pc, _, _ = run(14, 0x10E, 0x3462, {}, [], set(), exchanges=events,
                       port_read=lambda a: next(pending))
        assert pc == 0x1000 and not list(pending)
        actual = [(e['kind'], e['address'], e['value']) for e in events
                  if e['kind'].startswith('memory-') and 0xEFE0 <= e['address'] <= 0xEFFE]
        expected = []
        for low in [4] + [4, 0] * 23:
            expected.extend(('memory-write', addr, value) for addr, value in (
                (0xEFFE, 0xBB), (0xEFE6, 0xBB), (0xEFE4, 1), (0xEFE2, 15), (0xEFE0, low)))
            expected.extend(('memory-read', 0xEFE6, sample) for sample in samples)
        assert actual == expected
    # A stalled first item must never clear the control word or fetch XM.
    first_poll = next(i for i, e in enumerate(events) if e['kind'] == 'memory-read')
    stalled = []
    try:
        run(14, 0x10E, 0x3462, {}, [], set(), exchanges=stalled,
            port_read=lambda a: 0, limit=200)
    except RuntimeError as err:
        assert str(err) == 'no exit'
    else:
        raise AssertionError('stalled C did not block the recorder')
    assert stalled[:first_poll] == events[:first_poll]
    polls = stalled[first_poll:]
    assert len(polls) > 1 and all(e == dict(kind='memory-read', address=0xEFE6, value=0)
                                  for e in polls)
    print('Timer: immediate, delayed and stalled C responses')


if __name__ == '__main__':
    check_map()
    check_selector()
    check_samples()
    check_timer()
