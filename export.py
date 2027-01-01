#!/usr/bin/env python3
"""Turn holes.txt into records.txt (every punched row) and memory.txt (loaded words).

usage: export.py            (reads and writes in the current directory)
"""
rows = [line.split()[1] for line in open('holes.txt')]
word = lambda r: int(rows[r][6:].replace('.', '0'), 2)
punched = lambda r: r < len(rows) and '1' in rows[r]

HEADERS = [70, 112, 216, 264, 320, 378, 460]     # row of each length word; address follows


def load_blocks():
    """Return both words and physical row numbers keyed by XM address."""
    memory, origins = {}, {}
    for h in HEADERS:
        assert rows[h][:6] == '1.1..1' and rows[h + 1][:6] == '1.1.1.', h
        count, address = word(h) >> 8, word(h + 1)
        r = h + 2
        while not punched(r):
            r += 1
        for i in range(count):
            want = '1.1..1' if i % 2 == 0 else '1.1.1.'
            assert rows[r + i][:6] == want, r + i
            assert address + i not in memory
            memory[address + i] = word(r + i)
            origins[address + i] = r + i
        assert not punched(r + count), 'block longer than its header says'
    table = {memory[0x800 + i]: memory[0x801 + i] for i in range(0, 32, 2) if memory[0x800 + i]}
    heads = {word(h + 1): word(h) >> 8 for h in HEADERS[1:]}
    assert table == heads, 'table at 0800 does not match the block headers'
    return memory, origins


if __name__ == '__main__':
    memory, _ = load_blocks()
    with open('records.txt', 'w') as f:
        f.write('# row  columns 1-6  columns 7-22       word (column 7 = most significant bit)\n')
        for r in range(len(rows)):
            if punched(r):
                if r and not punched(r - 1):
                    f.write('\n')
                f.write('%04d   %s       %s   %04X\n' % (r, rows[r][:6], rows[r][6:], word(r)))

    with open('memory.txt', 'w') as f:
        for a in sorted({a & ~7 for a in memory}):
            f.write('%04X: %s\n' % (a, ' '.join('%04X' % memory[x] if x in memory else '----' for x in range(a, a + 8))))
    print('%d words in %d blocks; headers, lengths and table agree' % (len(memory), len(HEADERS)))
