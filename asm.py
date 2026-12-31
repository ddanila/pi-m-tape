#!/usr/bin/env python3
"""Write the tape's code as assembly in two notations, then assemble both back.

usage: asm.py    (reads memory.txt; writes asm/soviet.asm and asm/modern.asm)
soviet.asm uses the mnemonics of the 1979 manual. The manual writes programs in
hex, so the operand notation there is this project's own.
modern.asm uses the language of the "Elektronika S5 Assembly Language Handbook"
(0.17-draft) by Leo, and Leo's names for outside addresses.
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
M_OP = {1: 'ADD', 2: 'SUB', 3: 'CMP', 4: 'OR', 5: 'AND', 6: 'XOR', 7: 'FFS', 8: 'MOV', 10: 'SHR', 11: 'SHL'}
M_SP = {2: 'ASR', 3: 'SHL', 4: 'SHR'}
M_ROR = {8: 'CLR', 4: 'NOT', 2: 'INC', 1: 'DEC', 6: 'NEG', 10: 'ONE'}
M_BR = {15: 'SJMP', 8: 'JZ', 4: 'JL', 2: 'JG', 1: 'JOV', 6: 'JNZ', 10: 'JGE', 12: 'JLE', 14: 'JNOV'}
NAMES = {                                # Leo's names
    0x1000: ('RES_NEXT', 'finished, next command'),
    0x1042: ('RES_COMMAND', 'give the device with code R3 a command'),
    0x106C: ('RES_READ', 'R1 := reading from the device with code R3'),
    0x1072: ('RES_WAIT', 'probably wait for the device'),
    0x1090: ('RES_WRITE', 'write R1 to the device with code R3'),
    0x10A4: ('RES_XM_STORE', 'XM[R5] := R1'),
    0x10B8: ('RES_XM_LOAD', 'R1 := XM[R1]'),
    0x1276: ('RES_EXIT_STATUS', 'finished, device status in RB'),
    0x127E: ('RES_EXIT_PASS', 'finished, no failure found'),
    0x1282: ('RES_EXIT_FAIL', 'finished, failure found'),
    0xEF7C: ('DIN3', 'digital input 3'),
    0xEFE0: ('TIMER_A_LOW', 'timer channel A, low stage'),
    0xEFE2: ('TIMER_A_HIGH', 'timer channel A, high stage'),
    0xEFE4: ('TIMER_B', 'timer channel B'),
    0xEFE6: ('TIMER_C', 'timer channel C'),
    0xEFFE: ('TIMER_RESET', 'timer reset'),
    0xFF78: ('DOUT1', 'digital output 1'),
}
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
    reg = lambda n: 'PC' if n == 0 else 'R%X' % n
    op, r1 = w >> 12, reg(w >> 4 & 15)
    if w == 0:
        return '.WORD', '0x0000'
    if op >= 14:
        mask = w >> 8 & 15
        return (M_BR[mask], label(target)) if mask in M_BR else ('JMASK', '%d,%s' % (mask, label(target)))
    if op == 0:
        k = w >> 8
        if k == 6:
            return M_ROR[w & 15], r1
        if k == 13:
            return 'FUNC', '%s,#%d,%s' % (r1, w & 15, reg(nxt >> 4 & 15))
        return M_SP[k], '%s,#%d' % (r1, w & 15)
    if op == 8 and r1 == 'PC':
        return ('JMP', label(nxt)) if w == 0x8100 else ('RET', reg(w & 15))
    if op == 12:
        assert w >> 8 == 0xC1 and w & 15 == 0
        return 'CALL', '%s,%s' % (r1, label(nxt))
    src = operand(w, nxt, reg, lambda n: NAMES[n][0] if w >> 10 & 1 else '0x%04X' % n, lambda n: None)
    src = re.sub(r'^@(\w+)$', r'(\1)', src)
    return ('MOV', '%s,%s' % (src, r1)) if op == 9 else (M_OP[op], '%s,%s' % (r1, src))


def parse_operand(s, reg, value):
    """Return (mode nibble, register, extra words) for either notation."""
    for pattern, mode, word in ((r'@#(\w+)$', 5, 1), (r'#(\w+)$', 1, 1), (r'\((\w+)\)\+$', 1, 0),
                                (r'@(\w+)$|\((\w+)\)$', 4, 0), (r'(\w+)$', 0, 0)):
        m = re.match(pattern, s)
        if m:
            x = m.group(m.lastindex)
            return (mode, 0, [value(x)]) if word else (mode, reg(x), [])
    raise ValueError(s)


def statements(text):
    """Yield (label, None) or (name, operands) for each line."""
    for line in text.splitlines():
        line = line.split(';')[0].strip()
        if line.endswith(':'):
            yield line[:-1], None
        elif line:
            name, _, rest = line.partition(' ')
            yield name, [x.strip() for x in rest.split(',')] if rest.strip() else []


def assemble(text, encode, long_names):
    """Assemble one block; encode(name, operands, address, value) gives its words."""
    items, labels, addr = [], {}, RUN
    for name, ops in statements(text):
        if ops is None:
            labels[name] = addr
            continue
        items.append((addr, name, ops))
        extra = any(re.match(r'@?#', x) for x in ops) and not (name in ('SHL', 'SHR', 'ASR') and ops[1][0] == '#')
        addr += 4 if name in long_names or extra else 2
    outside = {name: a for a, (name, _) in NAMES.items()}

    def value(s):
        return labels[s] if s in labels else outside[s] if s in outside else int(re.sub('^(ext_|0x)', '', s), 16)

    return [w for addr, name, ops in items for w in encode(name, ops, addr, value)]


def branch(mask, addr, target):
    d = target - addr - 2
    assert -256 <= d < 256
    return [(0xE000 if d >= 0 else 0xF000) | mask << 8 | d & 255]


def general(op, r, s, reg, value):
    mode, r2, extra = parse_operand(s, reg, value)
    return [op << 12 | mode << 8 | reg(r) << 4 | r2] + extra


def encode_soviet(name, ops, addr, value):
    reg = lambda s: 0 if s == 'СчК' else int(s[2:], 16)
    if name == 'ЧИСЛО':
        return [int(ops[0], 16)]
    if name in ('ПВ', 'ПН'):
        words = branch(int(ops[0], 16), addr, value(ops[1]))
        assert words[0] >> 12 == {'ПВ': 14, 'ПН': 15}[name]
        return words
    if name == 'РОР':
        return [0x600 | reg(ops[0]) << 4 | int(ops[1], 2)]
    if name == 'ФСТ':
        return [0xD00 | reg(ops[1]) << 4 | ('УМН', 'ДЕЛ').index(ops[0]), reg(ops[2]) << 4]
    if name in inv(S_SP):
        return [inv(S_SP)[name] << 8 | reg(ops[0]) << 4 | int(ops[1])]
    return general(inv(S_OP)[name], ops[0], ops[1], reg, value)


def encode_modern(name, ops, addr, value):
    reg = lambda s: 0 if s == 'PC' else int(re.match(r'R([0-9A-F])$', s).group(1), 16)
    if name == '.WORD':
        return [int(ops[0], 16)]
    if name in inv(M_BR):
        return branch(inv(M_BR)[name], addr, value(ops[0]))
    if name == 'JMASK':
        return branch(int(ops[0]), addr, value(ops[1]))
    if name in inv(M_ROR):
        return [0x600 | reg(ops[0]) << 4 | inv(M_ROR)[name]]
    if name == 'FUNC':
        return [0xD00 | reg(ops[0]) << 4 | int(ops[1][1:]), reg(ops[2]) << 4]
    if name == 'JMP':
        return [0x8100, value(ops[0])]
    if name == 'RET':
        return [0x8000 | reg(ops[0])]
    if name == 'CALL':
        return [0xC100 | reg(ops[0]) << 4, value(ops[1])]
    if name in inv(M_SP) and ops[1][0] == '#':
        return [inv(M_SP)[name] << 8 | reg(ops[0]) << 4 | int(ops[1][1:])]
    if name == 'MOV' and not re.match(r'R[0-9A-F]$|PC$', ops[0]):      # to memory
        return general(9, ops[1], ops[0], reg, value)
    return general(inv(M_OP)[name], ops[0], ops[1], reg, value)


def block(base, n, render):
    is_modern, code, p = render is modern, [], 0
    while p < n:
        w, nxt = mem[base + p], mem.get(base + p + 1, 0)
        addr = RUN + 2 * p
        target = addr + 2 + (w & 255) - (256 if w >> 12 == 15 else 0) if w >> 13 == 7 else None
        code.append((addr, w, nxt, target))
        p += 2 if long_form(w) else 1
    inside = {a for a, *_ in code}
    subs = {nxt for _, w, nxt, _ in code if w >> 8 == 0xC1 and nxt in inside}
    marks = subs | {t for *_, t in code if t is not None}

    def label(a):
        if a not in inside:
            return NAMES[a][0] if is_modern else 'ext_%04X' % a
        if is_modern:                    # labels are unique in the whole file
            return 'OV%d_%s%04X' % (BLOCKS[base][0], 'SUB_' if a in subs else '', a)
        return ('sub_%04X' if a in subs else 'L_%04X') % a

    lines = []
    for addr, w, nxt, target in code:
        if addr in marks:
            lines.append('%s:' % label(addr))
        name, ops = render(w, nxt, target, label)
        if is_modern and w == 0x8000 and mem[base + (addr - RUN) // 2 - 2] == 0x8100 and addr not in marks:
            name, ops = '.WORD', '0x8000'            # filler after a jump, never reached
        raw = '%04X %04X' % (w, nxt) if long_form(w) else '%04X' % w
        lines.append('        %-6s %-*s ; %04X  %s' % (name, 23 if is_modern else 22, ops, addr, raw))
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
    'modern': '''; PI-M: Elektronika S5 (Электроника С5) code in modern assembly language.
;
; The language is that of the "Elektronika S5 Assembly Language Handbook"
; (0.17-draft) by Leo. The names of outside addresses and the descriptions of the
; overlays are Leo's too, see ALGORITHM.md. The labels are generated.
;
; The destination comes first. R1-RF registers (hexadecimal), PC = R0.
; #N constant, @#N the cell at address N, (Rn) the cell at Rn, (Rn)+ the same, then Rn += 2.
; CALL Rn,target   jump, return address in Rn       RET Rn   PC := Rn
; JZ JL JG JGE     last result zero, negative, positive, zero or positive
; JMASK 7,target   last result not zero, overflow included
; ONE Rn           Rn := 1
; FUNC Ra,#0,Rb    Rb := Rb * Ra     FUNC Ra,#1,Rb  Rb := Rb / Ra   (signed fractions)
; .ORG gives the place in memory.bin, .PHASE the address where the code runs.
; On the right: run address and code.
''',
}


def write_soviet():
    text = HEAD['soviet']
    for base in sorted(BLOCKS):
        slot, n = BLOCKS[base]
        body = block(base, n, soviet)
        bare = re.sub(r';.*', '', body)              # drop the hex column before assembling
        assert assemble(bare, encode_soviet, ('ФСТ',)) == [mem[base + k] for k in range(n)], '%04X' % base
        text += '\n; ==== Блок %04X, строка таблицы %d ====\n; %s\n\n%s' % (base, slot, ABOUT[base][0], body)
    open('asm/soviet.asm', 'w').write(text)
    print('soviet.asm: assembles back to all %d words' % sum(n for _, n in BLOCKS.values()))


def write_modern():
    text = HEAD['modern'] + '\n        .CPU   S5-12\n        .PCREL 2\n\n'
    for a, (name, about) in sorted(NAMES.items()):
        text += '%-15s .EQU 0x%04X          ; %s\n' % (name, a, about)
    text += '\n; ==== Overlay table: load address and length in words ====\n\n        .ORG   0x0000\n'
    for i in range(16):
        text += '        .WORD  0x%04X,0x%04X           ; %d\n' % (mem[0x800 + 2 * i], mem[0x801 + 2 * i], i)
    for base in sorted(BLOCKS):
        slot, n = BLOCKS[base]
        text += '\n; ==== Overlay %d, block %04X ====\n; %s\n\n' % (slot, base, ABOUT[base][1])
        text += '        .ORG   0x%04X\n        .PHASE 0x%04X\n' % (2 * (base - 0x800), RUN)
        text += block(base, n, modern) + '        .DEPHASE\n'
    text += '        .END\n'
    open('asm/modern.asm', 'w').write(text)

    # assemble the file as written, without its comments, and compare with the whole image
    image, bare = bytearray(os.path.getsize('memory.bin')), re.sub(r';.*', '', text)
    for part in bare.split('.ORG')[1:]:
        org, _, rest = part.partition('\n')
        rest = re.sub(r'\.(PHASE|DEPHASE|END)\b.*', '', rest)
        if int(org, 16) == 0:
            words = [int(x, 16) for x in re.findall(r'0x(\w+)', rest)]
        else:
            words = assemble(rest, encode_modern, ('FUNC', 'CALL', 'JMP'))
        for k, w in enumerate(words):
            image[int(org, 16) + 2 * k:int(org, 16) + 2 * k + 2] = w.to_bytes(2, 'big')
    assert image == open('memory.bin', 'rb').read()
    print('modern.asm: assembles back to memory.bin, %d bytes' % len(image))


os.makedirs('asm', exist_ok=True)
write_soviet()
write_modern()
