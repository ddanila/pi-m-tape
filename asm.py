#!/usr/bin/env python3
"""Write the tape's code as assembly in two notations, then assemble both back.

usage: asm.py    (reads memory.txt; writes asm/soviet.asm and asm/modern.asm)
Mnemonics in soviet.asm are the 1979 manual's. The manual writes programs in
hex, so the operand notation in both files is this project's own.
"""
import os
import re

mem = {}
for line in open('memory.txt'):
    a, ws = line.split(':')
    for i, x in enumerate(ws.split()):
        if x != '----':
            mem[int(a, 16) + i] = int(x, 16)
BLOCKS = {mem[0x800 + i]: (i // 2, mem[0x801 + i]) for i in range(0, 32, 2) if mem[0x800 + i]}
RUN = 0x20
ABOUT = {
    0x820: ('Запись результатов на регистратор (код BB), выдержки по таймеру EFE0-EFE6', 'Record results on a recorder (code BB), timed by the timer at EFE0-EFE6'),
    0x880: ('Опрос до пяти входов, выбор входа через FF78', 'Scan up to five inputs, selected through output FF78'),
    0x8B0: ('Вывод уставки или проверка состояния', 'Output a setting, or check the status'),
    0x8F0: ('Два отсчёта: отношение, умноженное на ОР7, или разность', 'Two readings: ratio times r7, or difference'),
    0x920: ('Отсчёты по сигналу EF7C или сравнение с допуском', 'Samples paced by EF7C, or comparison with a limit'),
    0x970: ('Поиск отметки «не годен» (2000)', 'Look for a "bad" mark (2000)'),
}
S_OP = {1: 'С', 2: 'В', 3: 'СР', 4: 'СЛ', 5: 'УЛ', 6: 'СМ', 7: 'ПЕ', 8: 'ВБ', 9: 'ГР', 10: 'ПЛ', 11: 'ЛЛ', 12: 'ПП', 13: 'Ц'}
S_SP = {2: 'АП', 3: 'ЛЛН', 4: 'ЛПН'}
M_OP = {1: 'ADD', 2: 'SUB', 3: 'CMP', 4: 'OR', 5: 'AND', 6: 'XOR', 7: 'CTZ', 10: 'SHR', 11: 'SHL', 12: 'CALL', 13: 'LOOP'}
M_SP = {2: 'ASR', 3: 'SHL', 4: 'SHR'}
M_ROR = {8: 'CLR', 4: 'NOT', 2: 'INC', 1: 'DEC', 6: 'NEG', 10: 'SET1'}
M_BR = {15: 'BRA', 8: 'BEQ', 7: 'BNE', 4: 'BMI', 2: 'BGT', 10: 'BGE', 12: 'BLE', 1: 'BVS'}
inv = lambda d: {v: k for k, v in d.items()}
long_form = lambda w: w >> 8 == 0x0D or 1 <= w >> 12 <= 13 and ((w >> 8 & 3) >= 2 or (w >> 8 & 3) == 1 and w & 15 == 0)


def operand(w, nxt, reg, num, label):
    """Second operand of a first-format instruction."""
    m, ind = w >> 8 & 3, w >> 10 & 1
    assert w >> 11 & 1 == 0 and m < 2, 'byte and indexed modes do not occur on this tape'
    if m == 0:
        return '@' + reg(w & 15) if ind else reg(w & 15)
    if w & 15:
        return ('@' if ind else '') + '(%s)+' % reg(w & 15)
    return ('@#' if ind else '#') + (label(nxt) or num(nxt))


def soviet(w, nxt, target, label):
    reg = lambda n: 'СчК' if n == 0 else 'ОР%X' % n
    op, r1 = w >> 12, reg(w >> 4 & 15)
    if w == 0:
        return 'ЧИСЛО', '0000'
    if op >= 14:
        return ('ПВ', 'ПН')[op - 14], '%X, %s' % (w >> 8 & 15, label(target))
    if op == 0:
        k = w >> 8
        if k == 6:
            return 'РОР', '%s, %s' % (r1, format(w & 15, '04b'))
        if k == 13:
            return 'ФСТ', '%s, %s, %s' % (('УМН', 'ДЕЛ')[w & 15], r1, reg(nxt >> 4 & 15))
        return S_SP[k], '%s, %d' % (r1, w & 15)
    jump = op == 12 or op == 8 and w & 0xF0 == 0
    return S_OP[op], '%s, %s' % (r1, operand(w, nxt, reg, lambda n: '%04X' % n, label if jump else lambda n: None))


def modern(w, nxt, target, label):
    reg = lambda n: 'pc' if n == 0 else 'r%d' % n
    num = lambda n: '0x%04X' % n
    op, r1 = w >> 12, reg(w >> 4 & 15)
    if w == 0:
        return '.word', '0x0000'
    if w == 0x8000:
        return 'NOP', ''
    if op >= 14:
        return M_BR[w >> 8 & 15], label(target)
    if op == 0:
        k = w >> 8
        if k == 6:
            return M_ROR[w & 15], r1
        if k == 13:
            return ('MULF', 'DIVF')[w & 15], '%s, %s' % (reg(nxt >> 4 & 15), r1)
        return M_SP[k], '%s, #%d' % (r1, w & 15)
    if op == 8 and r1 == 'pc':
        return ('JMP', label(nxt)) if w == 0x8100 else ('RET', reg(w & 15))
    if op == 12:
        assert w >> 8 == 0xC1 and w & 15 == 0
        return 'CALL', '%s, %s' % (label(nxt), r1)
    if op == 5 and w >> 8 == 0x50 and w & 15 == w >> 4 & 15:
        return 'TST', r1
    src = operand(w, nxt, reg, num, lambda n: None)
    src = re.sub(r'^@#(.*)', r'[\1]', src)
    src = re.sub(r'^@(\w+)$', r'[\1]', src)
    src = re.sub(r'^\((\w+)\)\+$', r'[\1++]', src)
    if op == 9:
        return 'ST', '%s, %s' % (src, r1)
    if op == 8:
        return 'LD' if src[0] == '[' else 'MOV', '%s, %s' % (r1, src)
    return M_OP[op], '%s, %s' % (r1, src)


def parse_operand(s, reg, value):
    """Return (mode nibble, register, extra words) for either notation."""
    for pattern, mode in ((r'^@#(\w+)$|^\[(0x\w+)\]$', 5), (r'^#(\w+)$', 1)):
        m = re.match(pattern, s)
        if m:
            return mode, 0, [value(next(g for g in m.groups() if g))]
    for pattern, mode in ((r'^\((\w+)\)\+$|^\[(\w+)\+\+\]$', 1), (r'^@(\w+)$|^\[(\w+)\]$', 4), (r'^(\w+)$', 0)):
        m = re.match(pattern, s)
        if m:
            return mode, reg(next(g for g in m.groups() if g)), []
    raise ValueError(s)


def assemble(text, dialect):
    """Assemble one block of either notation, using only instructions and labels."""
    items, labels, addr = [], {}, RUN
    one = {'СчК': 0, 'pc': 0}
    reg = lambda s: one[s] if s in one else int(s[2:], 16) if dialect == 'soviet' else int(s[1:])
    for line in text.splitlines():
        line = line.split(';')[0].strip()
        if not line:
            continue
        if line.endswith(':'):
            labels[line[:-1]] = addr
            continue
        name, _, rest = line.partition(' ')
        ops = [x.strip() for x in rest.split(',')] if rest.strip() else []
        extra = any(re.match(r'@?#(ext_|sub_|[0-9A-F]{4}$|0x)|\[0x', x) for x in ops)
        size = 2 if name in ('ФСТ', 'MULF', 'DIVF', 'CALL', 'JMP') or extra else 1
        items.append((addr, name, ops))
        addr += 2 * size

    def value(s):
        if s in labels:
            return labels[s]
        return int(re.sub('^(ext_|0x)', '', s), 16)

    out = []
    for addr, name, ops in items:
        def branch(mask, s):
            d = value(s) - addr - 2
            assert -256 <= d < 256
            return [(0xE000 if d >= 0 else 0xF000) | mask << 8 | d & 255]

        def first(op, r, s):
            mode, r2, extra = parse_operand(s, reg, value)
            return [op << 12 | mode << 8 | reg(r) << 4 | r2] + extra
        if dialect == 'soviet':
            if name == 'ЧИСЛО':
                out += [int(ops[0], 16)]
            elif name in ('ПВ', 'ПН'):
                word = branch(int(ops[0], 16), ops[1])
                assert word[0] >> 12 == {'ПВ': 14, 'ПН': 15}[name]
                out += word
            elif name == 'РОР':
                out += [0x600 | reg(ops[0]) << 4 | int(ops[1], 2)]
            elif name == 'ФСТ':
                out += [0xD00 | reg(ops[1]) << 4 | ('УМН', 'ДЕЛ').index(ops[0]), reg(ops[2]) << 4]
            elif name in inv(S_SP):
                out += [inv(S_SP)[name] << 8 | reg(ops[0]) << 4 | int(ops[1])]
            else:
                out += first(inv(S_OP)[name], *ops)
        elif name == '.word':
            out += [int(ops[0], 16)]
        elif name == 'NOP':
            out += [0x8000]
        elif name in inv(M_BR):
            out += branch(inv(M_BR)[name], ops[0])
        elif name in inv(M_ROR):
            out += [0x600 | reg(ops[0]) << 4 | inv(M_ROR)[name]]
        elif name in ('MULF', 'DIVF'):
            out += [0xD00 | reg(ops[1]) << 4 | (name == 'DIVF'), reg(ops[0]) << 4]
        elif name == 'JMP':
            out += [0x8100, value(ops[0])]
        elif name == 'RET':
            out += [0x8000 | reg(ops[0])]
        elif name == 'CALL':
            out += [0xC100 | reg(ops[1]) << 4, value(ops[0])]
        elif name == 'TST':
            out += [0x5000 | reg(ops[0]) * 17]
        elif name == 'ST':
            out += first(9, ops[1], ops[0])
        elif name in ('LD', 'MOV'):
            out += first(8, *ops)
        elif name in ('SHL', 'SHR', 'ASR') and re.match(r'#\d+$', ops[1]):
            out += [inv(M_SP)[name] << 8 | reg(ops[0]) << 4 | int(ops[1][1:])]
        else:
            out += first(inv(M_OP)[name], *ops)
    return out


def block(base, n, render):
    code, p = [], 0
    while p < n:
        w, nxt = mem[base + p], mem.get(base + p + 1, 0)
        addr = RUN + 2 * p
        target = addr + 2 + (w & 255) - (256 if w >> 12 == 15 else 0) if w >> 13 == 7 else None
        code.append((addr, w, nxt, target))
        p += 2 if long_form(w) else 1
    inside = {a for a, *_ in code}
    subs = {nxt for _, w, nxt, _ in code if w >> 8 == 0xC1 and nxt in inside}
    marks = subs | {t for *_, t in code if t is not None}
    label = lambda a: ('sub_%04X' if a in subs else 'L_%04X') % a if a in inside else 'ext_%04X' % a
    lines = []
    for addr, w, nxt, target in code:
        if addr in marks:
            lines.append('%s:' % label(addr))
        name, ops = render(w, nxt, target, label)
        raw = '%04X %04X' % (w, nxt) if long_form(w) else '%04X' % w
        lines.append(('        %-6s %-22s ; %04X  %s' % (name, ops, addr, raw)))
    return '\n'.join(lines) + '\n'


HEAD = {
    'soviet': '''; PI-M: программа ЭВМ «Электроника С5». Мнемоники по инструкции 1979 г.
;
; СчК - счётчик команд (регистр 0), ОР1-ОРF - общие регистры. Числа шестнадцатеричные,
; кроме числа сдвигов. #N - число в команде, @#N - ячейка с адресом N,
; @ОРn - ячейка по адресу в регистре, (ОРn)+ - то же с автоиндексацией.
; Запись операндов принята в этом проекте: в инструкции программы даны кодами.
;
; ВБ выборка в регистр        ГР загрузка регистра в память   СР сравнение
; С сложение  В вычитание     СЛ логическое сложение          УЛ логическое умножение
; ЛЛ, ЛЛН сдвиг влево         ЛПН сдвиг вправо                ПП переход к подпрограмме
; ПВ, ПН переход вперёд, назад по маске: 8 - нуль, 4 - меньше, 2 - больше, 1 - переполнение
; РОР работа с регистром: разряды 8 - обнулить, 4 - инвертировать, 2 - прибавить 1, 1 - вычесть 1
; ФСТ функция: УМН или ДЕЛ; второй регистр изменяется
; ext_NNNN - адрес вне ленты. Справа: адрес выполнения и код.
; Назначение блоков описано по работе Leo, см. ALGORITHM.md.
''',
    'modern': '''; PI-M: Elektronika S5 (Электроника С5) code in modern-style assembly.
; The notation is this project's own; destination comes first.
;
; r1-r15 registers (decimal), pc = register 0. #N constant, [N] memory or device,
; [r4] memory at r4, [r9++] the same, then r9 += 2.
; CALL target, rN   jump, return address in rN      RET rN   pc = rN
; BEQ BNE BMI BGT BGE   last result zero, not zero, negative, positive, zero or positive
; TST r   set flags from r (AND r, r)               SET1 r   r = 1    NEG r   r = -r
; MULF, DIVF   signed fractions                     NOP      8000, pc = pc
; ext_NNNN is an address not on the tape. On the right: run address and code.
; Block descriptions are based on the work of Leo, see ALGORITHM.md.
''',
}

os.makedirs('asm', exist_ok=True)
for i, (dialect, render) in enumerate((('soviet', soviet), ('modern', modern))):
    text, checked = HEAD[dialect], 0
    for base in sorted(BLOCKS):
        slot, n = BLOCKS[base]
        body = block(base, n, render)
        bare = re.sub(r';.*', '', body)              # drop the hex column before assembling
        assert assemble(bare, dialect) == [mem[base + k] for k in range(n)], '%s %04X' % (dialect, base)
        checked += n
        title = ('Блок %04X, строка таблицы %d' if i == 0 else 'Block %04X, table entry %d') % (base, slot)
        text += '\n; ==== %s ====\n; %s\n\n%s' % (title, ABOUT[base][i], body)
    open('asm/%s.asm' % dialect, 'w').write(text)
    print('%s.asm: assembles back to all %d words' % (dialect, checked))
