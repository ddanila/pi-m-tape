# What the six routines do

**This page is based on the work of Leo**, who reviewed the tape independently:
"PI-M tape: the reverse-engineered algorithm" and "PI-M tape: semantic
disassembly", 31 December 2026. The description of the routines, the names, the
separate memory XM, the timer and the device roles are Leo's findings. The text here is
a summary in our words. Our own checks are in the last section.

Codes, addresses and constants are hexadecimal; counts and bit numbers are decimal,
bit 0 being the lowest.

The adopted [МПСС references](references/mpss/README.md) add historical context
and a [first-divergence diagnostic workflow](references/mpss/RECONSTRUCTION.md),
not evidence for different instruction semantics or a recovered resident ABI.
`diagnose_overlays.py` traces the existing emulator with explicitly modeled
resident/device stand-ins; its event indices are not physical bus cycles.

## Memory

- The load addresses count words, not bytes. Read as С5 byte addresses the blocks
  would overlap: 90 words from 0820 would run over the blocks at 0880 and 08B0.
- They belong to a second memory, which Leo calls **XM**. Its kind is unknown.
  The main program copies a routine from XM to the С5's RAM at 0020 to run it.
- A routine reaches XM only through the main program: 10B8 loads a word, 10A4 stores one.

## Commands

The routines take parameters in R6 and R7. The proposed dispatcher uses
the low nibble of R6 as the slot number. Setup words `F801 0331` fit that
interpretation exactly. The other 52 post-load pairs with codes 51 and 52
would select empty slots. The missing program may handle other commands
itself or build the registers indirectly. [Dispatch test and evidence](references/mpss/RECONSTRUCTION.md#what-51-and-52-can-tell-us).

| Main program entry | Use |
| --- | --- |
| 10B8 | R1 = XM[R1] |
| 10A4 | XM[R5] = R1 |
| 106C | R1 = reading from the device with code R3 |
| 1090 | write R1 to the device with code R3 |
| 1042, 1072 | give the device R3 a command; probably wait for it |
| 1000 | finished |
| 1276 | finished, device status in RB |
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
    control = B1B5; delay; control = 0
    XM[R7] = read(D900); R7 = R7 + 1          (control = B1, then 0, before the store)
```

The store at 088C writes the full register B1B5. B5 is its low byte.
The later shift extracts B1. Which bits the hardware uses is unknown.
The apparent `RET PC` at 0899 copies the already advanced PC to itself and
continues with the store sequence.

**2, block 08B0: output a setting, or check the status**

```
if R6[7] = 0:  v = XM[R7][9..0]
               if XM[R7][11] = 1:  v = v * 0400 if v < 0010, else 4000
               write(BA, v)
else:          RB = read(8901) AND 3000
               if RB != 1000:  XM[R7] = XM[R7] OR 0800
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
if m = 0:
    repeat:
        wait for EF7C bit 5 = 0; control = 0; discard read(E940)
        XM[R7] = fix(read(E940)); R7 = R7 + 1
        n = n - 1; if n = 0: exit
        wait for EF7C bit 5 = 1; control = 0
else:
    XM[R7[11..0]] = 1000 if |XM[m] - XM[n]| <= XM[R7[15..12]], else 2000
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

The recorder only gets bits 0–11. In particular, both verdicts 1000 and
2000 would send just E000 if recorded directly. Any distinct indication
would need another representation or another path. The sample, search and
variable recorder loops test their counts after processing a word. The
tests use nonzero counts, since zero can wrap to FFFF on the first decrement.

Together: 1 and 14 read inputs and record them; 7 or 9 measure, 9 marks a result
good (1000) or bad (2000), and 13 looks for a bad one.

## The computer

Leo concludes that it is a **С5-12 or С5-11**:

- Their RAM is 128 words, enough for one routine at a time, which explains the
  second memory. 1000 is the first address of their ROM and a start address.
- They have exactly two «Функция» commands, multiply and divide (1979 manual,
  p. 34). The tape uses just these.
- Their channels have 8 bits (p. 36), and the output of routine 1 is shifted to fit.
- Registers can be reached through their memory addresses, as block 08F0 does.

The С5-01 and С5-02 would also run the code, but have enough RAM to hold all six
routines at once, so they are less likely.

Leo's sources, which we have not seen: the С5-12 command manual (1978), the С5-11
technical description (1976), the С5-12 operating manual (1978), Sumin and
Vasiliev (1983) and the 1985 factory handbook.

`asm/modern.asm` is written in the language of Leo's "Elektronika S5 Assembly
Language Handbook" (0.17-draft, 2026).

## What we checked

- `check_overlays.py` runs the tape words in an emulator written separately from
  Leo's. 2400 random commands gave exactly the results described above, and all 220
  reachable instructions were executed. The main program and the devices are
  stand-ins, so this confirms the routines, not the roles of those.
- We also check the ordered exchanges, RB on status exit, and R8 on search
  exit. [Reconstruction tests](check_reconstruction.py) keep XM across calls
  to test the input-to-recorder and measurement-to-verdict paths.
- The conversion by 7004 is right for all 1024 magnitudes.
- The last bit of a ratio with negative readings is not certain, because the
  manuals do not state the rounding.
