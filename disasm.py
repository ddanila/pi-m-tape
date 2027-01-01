#!/usr/bin/env python3
"""Disassemble memory.txt as Электроника С5 code into listing.txt.

Instruction set: «Микро-ЭВМ семейства "Электроника С5". Инструкция по
программированию», 1979, sections 2.2-2.6. Page numbers in comments are its own.
"""
mem = {}
for line in open('memory.txt'):
    a, ws = line.split(':')
    for i, x in enumerate(ws.split()):
        if x != '----':
            mem[int(a, 16) + i] = int(x, 16)
BLOCKS = {mem[0x800 + i]: (i // 2, mem[0x801 + i]) for i in range(0, 32, 2) if mem[0x800 + i]}
RUN = 0x20                               # byte address where a block runs, see README
BINARY = {1: ('С', '+'), 2: ('В', '-'), 4: ('СЛ', '|'), 5: ('УЛ', '&'), 6: ('СМ', '^'), 10: ('ПЛ', '>>'), 11: ('ЛЛ', '<<')}
reg = lambda n: 'PC' if n == 0 else 'R%X' % n


def condition(mask):                     # p. 28: result 0 zero, 1 negative, 2 positive, 3 overflow
    names = {0xF: '', 0x8: 'if zero', 0x7: 'if not zero', 0x4: 'if negative', 0x2: 'if positive',
             0xA: 'if zero or positive', 0xC: 'if zero or negative', 0x1: 'if overflow'}
    return names.get(mask, 'if result in mask %X' % mask)


def decode(w, nxt, addr):
    """Return (words used, mnemonic, meaning, jump target)."""
    op, mod, r1, r2 = w >> 12, w >> 8 & 15, w >> 4 & 15, w & 15
    if op >= 14:                         # p. 27-29
        target = addr + 2 + (w & 255) - (256 if op == 15 else 0)
        return 1, 'ПВ' if op == 14 else 'ПН', 'goto %04X %s' % (target, condition(mod)), target
    if op == 0:                          # p. 29-35
        a = reg(r1)
        if mod in (2, 3, 4):
            return 1, {2: 'АП', 3: 'ЛЛН', 4: 'ЛПН'}[mod], '%s %s= %d%s' % (
                a, '<<' if mod == 3 else '>>', r2, ' (arithmetic)' if mod == 2 else ''), None
        if mod == 6:
            steps = [s for bit, s in ((8, '%s = 0'), (4, '%s = ~%s'), (2, '%s += 1'), (1, '%s -= 1')) if r2 & bit]
            return 1, 'РОР', '; '.join(s.replace('%s', a) for s in steps) or 'set flags from ' + a, None
        if mod == 13 and r2 in (0, 1) and nxt & 0xFF0F == 0:
            b = reg(nxt >> 4 & 15)
            return 2, 'ФСТ', '%s = %s %s %s (fraction)' % (b, b, '*/'[r2], a), None
        if mod == 15 and r1 == 0 and r2 in (0, 2, 4):
            return 1, 'СТ', {0: 'halt', 2: 'enable interrupts', 4: 'disable interrupts'}[r2], None
        if w == 0:
            return 1, '-', 'zero word', None
        raise ValueError('%04X' % w)
    byte, ind, m = mod >> 3, mod >> 2 & 1, mod & 3   # p. 17-23
    size = 2 if m >= 2 or (m == 1 and r2 == 0) else 1
    if m == 0:
        src = reg(r2)
    elif m == 1:
        src = '#%04X' % nxt if r2 == 0 else '[%s++]' % reg(r2)
    else:
        src = '[%s + %04X]' % (reg(r2), nxt)
    if ind:
        src = '[%04X]' % nxt if m == 1 and r2 == 0 else '[%s]' % src
    if byte and mod != 8:
        src = 'byte ' + src
    a = reg(r1)
    if op in BINARY:
        name, sign = BINARY[op]
        return size, name, ('%s = %s %s %s' % (src, a, sign, src) if m == 2 and op < 7 else '%s = %s %s %s' % (a, a, sign, src)), None
    if op == 3:
        return size, 'СР', 'compare %s with %s' % (a, src), None
    if op == 7:
        return size, 'ПЕ', '%s = number of lowest 1 bit in %s' % (a, src), None
    if op == 8:
        if r1 == 0:
            return size, 'ВБ', 'goto ' + src.lstrip('#'), nxt if src[0] == '#' else None
        return size, 'ВБ', '%s = %s' % (a, src), None
    if op == 9:
        return size, 'ГР', '%s = %s' % (src, a), None
    if op == 12:
        return size, 'ПП', 'call %s, return address in %s' % (src.lstrip('#'), a), nxt if src[0] == '#' else None
    return size, 'Ц', '%s += %d; goto %s if not zero' % (a, 1 if byte and mod != 8 else 2, src.lstrip('#')), None


# Inferred from the caller and checked against modeled exchanges. Keys are
# word addresses, since different overlays reuse the same byte PCs.
CALLS = {
    0x0836: (0x10B8, 'read XM[R8] for recorder'),
    0x0853: (0x1090, 'send RF to 00BB, probable card punch, before timer setup'),
    0x0893: (0x106C, 'read selected input D900'),
    0x089B: (0x10A4, 'save input at XM[R7]'),
    0x08B6: (0x106C, 'read 8901, retain bits 13:12 in RB'),
    0x08C1: (0x10B8, 'read XM[R7] on status mismatch'),
    0x08C5: (0x10A4, 'write back with bit 11 set'),
    0x08CB: (0x10B8, 'read setting XM[R7]'),
    0x08DC: (0x1090, 'send setting to 00BA'),
    0x08F6: (0x106C, 'read E940 into R1, then save in RC or RD'),
    0x08FE: (0x1042, 'issue A904 between the two readings'),
    0x0900: (0x1072, 'probable wait after A904'),
    0x0916: (0x10A4, 'store ratio or difference at XM[R5]'),
    0x0931: (0x106C, 'discard first E940 reading'),
    0x0935: (0x106C, 'keep second E940 reading'),
    0x093C: (0x10A4, 'save converted sample at XM[R7]'),
    0x094C: (0x10B8, 'read XM[m] for comparison'),
    0x0950: (0x10B8, 'read XM[n] for comparison'),
    0x095B: (0x10B8, 'read limit selected by original R7 high nibble'),
    0x0965: (0x10A4, 'store verdict 1000 or 2000 at XM[R7] (masked), both blank on BB'),
    0x097C: (0x10B8, 'check XM[RA] for 2000, stop at first match'),
}
NOTES = {
    # УСК-6 hypothesis, see references/USK6.md. Column numbers are decimal.
    0x0825: 'one-hot marker, candidate card number in column 1',
    0x0827: 'first five XM cells also written by setup F801 0331',
    0x0829: '21 fixed words, candidate card columns 2-22',
    0x0831: 'variable block starts at candidate column 23, count 58 would fill card',
    0x0876: 'E tag ends a 12-bit group even for a blank column',
    # С5-12 ТО 3.035.315, tables 1–3 and §§6.3.5–9. Logical levels.
    0x0856: 'reset all timer channels by access; RB=00F4 item or 00F0 pause',
    0x0858: 'program C (R3=00BB if preserved by 1090)',
    0x085B: 'program B with 1',
    0x085F: 'load upper A stage first (F)',
    0x0863: 'lower A stage admits input clock (4 item, 0 pause)',
    0x0865: 'read C counter; retry while the whole word is zero',
    0x088A: 'ЦВых1 replace byte; one logical zero in bits 7..3',
    0x088C: 'control word B1B5, low byte B5',
    0x0899: 'PC already advanced: fall through, not a subroutine return',
    0x08F8: 'byte addresses 0018, 001A alias task 0 RC, RD',
    0x091A: 'first minus second cancels a shared additive offset, A904 function unknown',
    0x090D: 'Q15 dividend RD, divisor RC, magnitude overflow gives RD=0 and result code 3',
    0x090F: 'Q15 multiplier RD receives the product, 240 clocks after 260 for division',
    0x0911: 'only the scaled value survives in RD on the ratio path, no saved division flag',
    0x0928: 'ЦВХ3 wait for logical 0020 clear; no read-clear command',
    0x0940: 'last sample skips re-arm',
    0x0941: 'ЦВХ3 wait for logical 0020 set; other bits ignored',
    0x0953: 'overflow falls through to negate the wrapped difference',
    0x095E: 'only positive selects 2000, equality at either limit and overflow give 1000',
    0x0977: 'retouched row 472: extract count from high nibble',
    0x097A: 'R8 keeps the low 12 bits of the caller parameter on both exits',
    0x097E: 'advance before the test, so RA-1 identifies a matching cell',
    0x0984: 'window exhausted with R9=0, no automatic recorder call',
    0x0986: 'first failure, R9 still includes this cell, R9-1 remain',
    0x0982: 'initial zero count wraps to FFFF after first non-match',
}


def annotation(tape, w, nxt):
    if tape in CALLS:
        target, note = CALLS[tape]
        assert w == 0xC120 and nxt == target, hex(tape)
        return '  ; ' + note
    return '  ; ' + NOTES[tape] if tape in NOTES else ''


def main():
    from export import load_blocks
    memory, rows = load_blocks()
    assert memory == mem, 'memory.txt differs from punched rows'

    out, words, outside = [], 0, {}
    for base in sorted(BLOCKS):
        slot, n = BLOCKS[base]
        lines, targets, p = {}, set(), 0
        while p < n:
            addr = RUN + 2 * p
            size, name, text, target = decode(mem[base + p], mem.get(base + p + 1, 0), addr)
            code = ' '.join('%04X' % mem[base + p + i] for i in range(size))
            lines[addr] = (base + p, code, name, text)
            if target is not None:
                targets.add(target)
            p += size
        assert p == n, 'instruction crosses the end of block %04X' % base
        words += n
        for t in targets:
            if RUN <= t < RUN + 2 * n:
                assert t in lines, 'target %04X is inside an instruction' % t
            else:
                outside.setdefault(t, set()).add(base)
        out.append('\n; ---- block %04X, table entry %d, %d words ----' % (base, slot, n))
        for addr, (tape, code, name, text) in lines.items():
            note = annotation(tape, mem[tape], mem.get(tape + 1))
            out.append('%s %04X  %04X  %04d  %-9s  %-4s %s%s' % (
                '>' if addr in targets else ' ', addr, tape, rows[tape], code, name, text.rstrip(), note))
    head = ['; Электроника С5 code from the PI-M tape.',
            '; Columns: run address (bytes), load address (words), first film row (decimal), code, manual mnemonic, meaning.',
            '; > marks a jump or call target. PC = register 0. Values and register numbers are hex.',
            '; Trailing notes give the inferred role at each call site. The resident code is absent.',
            '; Outside addresses used: ' + ', '.join('%04X' % t for t in sorted(outside))]
    open('listing.txt', 'w').write('\n'.join(head + out) + '\n')
    print('%d words decoded, %d blocks, no invalid codes, all local targets on instructions' % (words, len(BLOCKS)))
    print(head[-1][2:])


if __name__ == '__main__':
    main()
