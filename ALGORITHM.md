# What the six routines do

**This page is based on the work of Leo**, who reviewed the tape independently:
"PI-M tape: the reverse-engineered algorithm" and "PI-M tape: semantic
disassembly", 31 December 2026. The description of the routines, the names, the
separate memory XM, the timer and the device roles are Leo's findings. The text here is
a summary in our words. Our own checks and remarks are in the last two sections.

Codes, addresses and constants are hexadecimal; counts and bit numbers are decimal,
bit 0 being the lowest.

## Memory

- The load addresses count words, not bytes. Read as С5 byte addresses the blocks
  would overlap: 90 words from 0820 would run over the blocks at 0880 and 08B0.
- They belong to a second memory, which Leo calls **XM**. Its kind is unknown.
  The resident program copies a routine from XM to the С5's RAM at 0020 to run it.
- A routine reaches XM only through the resident program: 10B8 loads a word, 10A4 stores one.

## Commands

The resident program takes commands of two words, R6 and R7. The last hex digit of
R6 is the routine number; the other digits are parameters. The setup group holds
`F801 0331`: routine 1, all five inputs, results at XM 0331. This is inferred.

| Resident entry | Use |
| --- | --- |
| 10B8 | R1 = XM[R1] |
| 10A4 | XM[R5] = R1 |
| 106C | R1 = reading from the device with code R3 |
| 1090 | write R1 to the device with code R3 |
| 1042, 1072 | give the device R3 a command; probably wait for it |
| 1000 | finished |
| 1276 | finished, device status in R11 |
| 127E, 1282 | passed, failed |

| Device code | Probable device |
| --- | --- |
| D900 | digital inputs, one of five selected by output FF78 |
| 8901 | status of the controlled output |
| E940 | analog-digital converter: sign and 10 bits |
| A904 | switches the converter to the second signal |
| BA | controlled output, value up to 4000 |
| BB | recorder with 12 positions in a line, a printer or a punch |

## Routines

`XM[a]` is a word of XM, `R6[11..8]` is bits 11 to 8, `control` is the cell at R4.
`fix` turns a negative reading from ones' to two's complement by adding 7004.

**1, block 0880: scan up to five inputs**

```
for bit = 15 down to 11, if R6[bit] = 1:
    output FF78 = high byte of NOT (1 << bit)
    control = B5; delay; control = 0
    XM[R7] = read(D900); R7 = R7 + 1          (control = B1, then 0, before the store)
```

**2, block 08B0: output a setting, or check the status**

```
if R6[7] = 0:  v = XM[R7][9..0]
               if XM[R7][11] = 1:  v = v * 0400 if v < 0010, else 4000
               write(BA, v)
else:          if read(8901) AND 3000 is not 1000:  XM[R7] = XM[R7] OR 0800
               leave through 1276
```

**7, block 08F0: ratio or difference of two readings**

```
a = fix(read(E940)); command(A904); wait; b = fix(read(E940))
XM[R6[11..8]] = b / a * R7 if R6[4] = 0, else a - b      (signed fractions)
```

The ratio is 0 when b is not smaller than a in magnitude.

**9, block 0920: take samples, or compare with a limit**

```
n = R6[11..8]; m = R6[7..4]
if m = 0:  n times: wait for bit 5 of EF7C to be 0; drop one reading;
                    XM[R7] = fix(read(E940)); R7 = R7 + 1; wait for bit 5 to be 1
else:      XM[R7[11..0]] = 1000 if |XM[m] - XM[n]| <= XM[R7[15..12]], else 2000
```

**13, block 0970: find a failure**

```
look at R7[15..12] cells from XM[R6[11..4]]; R8 = R7[11..0]
leave through 1282 if one holds 2000, else through 127E
```

**14, block 0820: record results**

```
record(1 << R7[3..0]); record XM[0331] to XM[0345]; record R6[15..8] words from XM[R7[15..4]]
record(w): send each nonzero group of three bits, w[2..0], w[5..3], w[8..6], as A000 OR group;
           always send w[11..9] as E000 OR group; then pause
```

Every item sent to BB is timed by the computer's own timer at EFE0-EFE6, reset
through EFFE: 60 input pulses for an item, 240 for the pause.

Together: 1 and 14 read inputs and record them; 7 or 9 measure, 9 marks a result
good (1000) or bad (2000), and 13 looks for a bad one.

## The computer

Leo concludes **С5-12 or С5-11**. In these, RAM is 128 words, enough for one routine
at a time, and 1000 is the first ROM address and a start address. The С5-02 is possible but
less likely: its RAM would hold all six routines at once, and it starts at 6000.
Leo's sources, which we have not seen: the С5-12 command manual (1978), the С5-11
technical description (1976), the С5-12 operating manual (1978), and Sumin and
Vasiliev (1983).

The handbook Leo used, "Elektronika S5 Assembly Language Handbook" (0.17-draft,
22 December 2026), adds two points. We have not seen the originals it cites.

- **Later models are ruled out.** Block 08F0 reaches registers 12 and 13 through
  their memory addresses, which the 1985 factory handbook forbids on the С5-21
  and С5-21M. The 586/1827ВЕ1 has no «Функция» command.
- **The published С5-11 monitor is not the missing resident program.** It also
  starts at 1000 (Sumin and Vasiliev, table 5.1), but has only 256 words, up to
  11FE, while the tape needs entries up to 1282. Its code at 10A4 sets a register from
  a keyboard command and is not a store routine.

## What we checked

- `check_overlays.py` runs the tape words in an emulator written separately from
  Leo's. 2400 random commands gave exactly the results described above. All
  220 reachable instructions were executed, the same count as Leo's; the other three
  words are filler. The resident program and devices are stand-ins, so this
  confirms the routines, not the roles of those.
- The last bit of a ratio with negative readings is not certain: the emulators
  assume a rounding rule that the manuals do not state.
- The conversion by 7004 is right for all 1024 magnitudes.
- The 1979 programming manual supports the choice of computer. The С5-01, С5-11 and
  С5-12 have only two «Функция» commands, multiply and divide (p. 34), and the tape
  uses just these. The same models have 8-bit channels (p. 36), one 8-bit and two
  4-bit timers, and the С5-11 and С5-12 have 128 words of RAM (table 1).
- The С5-01 shares those commands, channels and timers. Its 3K words of RAM
  would hold all six routines, so it is less likely for the same reason as the С5-02.

## Our remark on the test steps

Leo counts one call of the six routines on the tape, `F801 0331`. That holds for words
with column code 51. Steps 0351 and 0400-0420 also have words ending in D and 1
(`0FFD` to `099D`, `0811`, `0821`), but with column code 20. Read as routine 13 with
R7 = 0000, the first group would search 65,536 cells, so they are probably not
calls of routine 13. The meaning of code 20 remains open.
