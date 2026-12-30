#!/usr/bin/env python3
"""Write binaries, a structural listing and the numbered test steps.

usage: analyse.py    (reads holes.txt and memory.txt in the current directory)
Mnemonics in listing.txt are guesses from context, not a known instruction set.
"""
import struct
rows = [l.split()[1].replace('.', '0') for l in open('holes.txt')]
mem = {}
for line in open('memory.txt'):
    a, ws = line.split(':')
    for i, x in enumerate(ws.split()):
        if x != '----':
            mem[int(a, 16) + i] = int(x, 16)
CODE = [(a, n) for a, n in ((mem[0x800 + i], mem[0x801 + i]) for i in range(0, 32, 2)) if a]

with open('memory.bin', 'wb') as f:      # 0800-0987, big endian; gaps are zero
    f.write(b''.join(struct.pack('>H', mem.get(a, 0)) for a in range(0x800, max(mem) + 1)))
with open('rows.bin', 'wb') as f:        # punched rows, 22 bits right aligned in 3 bytes
    f.write(b''.join(int(r, 2).to_bytes(3, 'big') for r in rows if '1' in r))

GUESS = {0x80: 'move', 0x81: 'move', 0x85: 'read', 0x95: 'write', 0x94: 'write (Rs)', 0x50: 'and', 0x51: 'and',
         0x40: 'or', 0x41: 'or', 0x30: 'test', 0x31: 'test', 0xC1: 'call', 0x04: 'shift right', 0x06: 'shift left'}


def length(w):
    """Two words when the mode nibble is 1 or 5 and the last nibble is 0."""
    return 2 if 1 <= w >> 12 < 14 and (w >> 8 & 15) in (1, 5) and w & 15 == 0 else 1


starts, jumps, out = set(), [], []
for base, n in sorted(CODE):
    out.append('\nblock %04X, %d words' % (base, n))
    p = base
    while p < base + n:
        w, k = mem[p], length(mem[p])
        starts.add(p)
        text = '%04X  %04X %s' % (p, w, '%04X' % mem[p + 1] if k == 2 else '    ')
        if w >> 13 == 7:
            t = p + 1 + ((w & 255) - (256 if w & 0x1000 else 0)) // 2
            jumps.append((t, base, n))
            text += '  jump, condition %X, to %04X' % (w >> 8 & 15, t)
        elif w >> 8 in GUESS:
            text += '  %s R%d, ' % (GUESS[w >> 8], w >> 4 & 15)
            text += '%04X' % mem[p + 1] if k == 2 else '%d' % (w & 15) if w >> 8 in (4, 6) else 'R%d' % (w & 15)
        out.append(text)
        p += k
    assert p == base + n
hit = sum(t in starts and b <= t < b + n for t, b, n in jumps)
print('%d of %d relative jumps land on an instruction in their own block' % (hit, len(jumps)))
open('listing.txt', 'w').write('Structure is tested; operation names are guesses.\n' + '\n'.join(out) + '\n')

with open('steps.txt', 'w') as f:
    f.write('# code (octal, columns 1-6) : value (hex, columns 7-22). Code 74 is the decimal step number.\n')
    f.write('setup')
    for r in rows[494:-1]:
        if '1' in r:
            c, v = int(r[:6], 2), int(r[6:], 2)
            f.write('\n\nstep %04X' % v if c == 0o74 else ' %02o:%04X' % (c, v))
    f.write('\n')
