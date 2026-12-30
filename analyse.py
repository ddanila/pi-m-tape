#!/usr/bin/env python3
"""Write binaries and the numbered test steps.

usage: analyse.py    (reads holes.txt and memory.txt in the current directory)
"""
import struct
rows = [l.split()[1].replace('.', '0') for l in open('holes.txt')]
mem = {}
for line in open('memory.txt'):
    a, ws = line.split(':')
    for i, x in enumerate(ws.split()):
        if x != '----':
            mem[int(a, 16) + i] = int(x, 16)

with open('memory.bin', 'wb') as f:      # 0800-0987, big endian; gaps are zero
    f.write(b''.join(struct.pack('>H', mem.get(a, 0)) for a in range(0x800, max(mem) + 1)))
with open('rows.bin', 'wb') as f:        # punched rows, 22 bits right aligned in 3 bytes
    f.write(b''.join(int(r, 2).to_bytes(3, 'big') for r in rows if '1' in r))

with open('steps.txt', 'w') as f:
    f.write('# code (octal, columns 1-6) : value (hex, columns 7-22). Code 74 is the decimal step number.\n')
    f.write('setup')
    for r in rows[494:-1]:
        if '1' in r:
            c, v = int(r[:6], 2), int(r[6:], 2)
            f.write('\n\nstep %04X' % v if c == 0o74 else ' %02o:%04X' % (c, v))
    f.write('\n')
