#!/usr/bin/env python3
"""Read a diagnose_overlays.py slot 14 trace from stdin and show candidate card columns."""
import json
import sys


def columns(writes):
    """Undo the sparse three-bit groups in the BB stream, preserving blank columns."""
    value = previous = 0
    for w in writes:
        if w & ~0x0E00 == 0xE000:
            yield value | (w & 0x0E00)
            value = previous = 0
            continue
        if w & ~0x01FF != 0xA000:
            raise ValueError(f'unexpected BB write {w:04X}')
        bits = w & 0x1FF
        group = next((m for m in (7, 0x38, 0x1C0) if bits & m), 0)
        if group <= previous or bits & ~group:
            raise ValueError(f'invalid or unordered group {w:04X}')
        value |= bits
        previous = group
    if previous:
        raise ValueError('unfinished column')


def recorder_words(log):
    """Read the compact emulator log for a single recorder call."""
    def writes():
        for event in log:
            if event[0] == 'write':
                if event[1] != 0xBB:
                    raise ValueError('unexpected device in recorder log')
                yield event[2]
    return columns(writes())


def from_trace(events):
    if not events or events[-1]['kind'] != 'exit' or events[-1]['address'] != 0x1000:
        raise ValueError('expected a completed trace')
    if any(e['slot'] != 14 for e in events):
        raise ValueError('expected slot 14')
    if events[0]['kind'] != 'instruction' or events[0]['tape_address'] != 0x820:
        raise ValueError('missing recorder entry')
    r6, r7 = events[0]['registers'][6:8]
    count = (r6 >> 8) or 65536
    values = list(columns(e['value'] for e in events
                          if e['kind'] == 'device-write' and e['address'] == 0xBB))
    reads = [e['address'] for e in events if e['kind'] == 'xm-read']
    expected = list(range(0x331, 0x346)) + [((r7 >> 4) + i) & 0xFFFF for i in range(count)]
    if len(values) != len(reads) + 1 or reads != expected:
        raise ValueError('unexpected number of columns or XM layout')
    return values, [None] + reads


def display(values, addresses):
    print('Candidate card, assuming one E-group per column starting at column 1')
    print('col  XM    hex  bits 11 to 0   proposed field')
    for i, (v, address) in enumerate(zip(values, addresses), 1):
        field = next(label for end, label in (
            (1, 'card number'), (6, 'unit'), (11, 'item'), (13, 'type'),
            (16, 'system'), (18, 'program'), (23, 'date'), (80, 'result'),
            (len(values), 'beyond card')) if i <= end)
        source = 'R7  ' if address is None else f'{address:04X}'
        print(f'{i:3}  {source}  {v:03X}  {v:012b}   {field}')
    print(f'{len(values)} columns emitted, {len(values) - 80:+d} relative to a full card')


if __name__ == '__main__':
    try:
        display(*from_trace(json.load(sys.stdin)['result']['trace']))
    except (ValueError, KeyError, TypeError) as exc:
        sys.exit(f'Expected a slot 14 trace from diagnose_overlays.py ({exc})')
