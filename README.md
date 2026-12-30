# PI-M punched tape

Full reading of a program tape punched in 70 mm film, from one stitched scan
(1064 x 29256 pixels, supplied as PNG and JPEG).

| File | Content |
| --- | --- |
| `holes.txt` | Every tape row, blank ones included, as 22 columns (`1` = hole) |
| `records.txt` | Punched rows only, split into 6 + 16 columns, with the 16 in hex |
| `memory.txt` | The words from the seven load blocks, by address |
| `memory.bin`, `rows.bin` | The same as binary: words from 0800, big endian; and punched rows as 3 bytes each |
| `listing.txt` | Structural listing of the code, with guessed operation names |
| `steps.txt` | The numbered test steps |
| `scan/` | JPEG, leader photo and checksums; the 60 MB PNG stays local |

## Leader

Handwritten:

> НАЧАЛО ПРОГРАММЫ / PI-M / Поверка PI-M / „ПОВЕРКА“ / ЗАВ. N 34803860688 / ЛЕНТА 1/1

("Start of program PI-M, PI-M verification, serial no. 34803860688, tape 1 of 1".)
The scan and a photo of the film (`scan/leader-photo.jpg`) read the same.
Below are a smudged triangular stamp, unreadable, and a diamond stamp with "6".
Rows 0-10 are a title in dots: `|PI-M|`. From the back of the film it is
mirrored and looks like `M-19` (`scan/title-back-photo.jpg`). The scan shows the
front: the title reads correctly and the index holes are on the left.

## Format

- Film about 70 mm wide, by slide rule (`scan/width-photo.jpg`) and by the scan
  at its stated 300 dpi. From the scan: perforation pitch 4.74 mm, row pitch
  1.58 mm, column pitch 2.2 mm. Title to final row is about 2.3 m.
- Stored on a light grey flanged spool with a keyed centre hole
  (`scan/spool-photo.jpg`). No markings are visible on the flange shown.
- 22 columns; three rows per film perforation; a round index hole every 15 rows.
- 1461 rows from the title to the final full row, 969 punched, 5310 holes.
- Rows 43 and 1460 are fully punched and frame the program.
- Columns 1-6 look like a command code and columns 7-22 a 16-bit value,
  most significant bit first. This is inferred from the load blocks.
- Rows 70-488 hold seven load blocks, 350 words. Each has a length (high byte),
  an address, then words whose prefixes alternate `1.1..1` and `1.1.1.`.
- The first block, at 0800, lists the address and length of the other six.
- Rows 494-1449 are a setup group and 38 numbered test steps (0010 to 0490).
  Column code 74 (octal) carries the step number in decimal digits.

## Meaning

The load blocks are machine code, not text.

- Words read as operation, mode, register, register, four bits each. Register
  numbers run up to F. Mode 1 or 5 with a last digit of 0 takes a second word.
- Words starting E and F are relative jumps, forward and back, with a condition
  digit and a byte offset from the next word. All 37 land on an instruction in
  the same block. Other offset rules tried gave 22 to 25.
- R0 is the program counter. `C1A0 004A` calls and saves the return address in
  R10; `800A` (R0 = R10) returns. `C1C0 005E` and `800C` do the same with R12.
- The two calls fit if block 0820 runs at byte address 0020: the targets are
  then 0835 and 083F, each right after code that cannot fall through, and each
  routine ends with the matching return. So the table at 0800 probably lists
  overlays that are copied to 0020 before running.
- `C120 xxxx` is the same call with R2. Its six targets (1042 to 10B8) and the exits to
  1000, 1276, 127E and 1282 are taken to be a resident program not on this tape.
- Absolute addresses near EF7C and EFE0-EFFE look like device registers. One
  loop reads EF7C and tests bit 0020, as when waiting for a device.
- Test steps contain round binary numbers (03E8 = 1000, 1770 = 6000) and a
  value that rises and falls over steps 40-190. What they set is unknown.

Text was searched as 5, 6, 7 and 8 bit codes (ITA2 Latin, DEC and ASCII sixbit,
ASCII, KOI-7, KOI-8, CP866, EBCDIC), at every bit offset, inverted and
bit-reversed. Nothing stood out from the same words shuffled. Cyrillic MTK-2,
DKOI and BCD codes were not tried.

The machine is not identified. Электроника НЦ-03Т looks unlikely: the
[K1801VE1 sheet](https://www.1801bm1.com/files/retro/1801/ve1/K1801BE1.pdf)
implies four general registers. PDP-11 and TMS9900 do not fit the jumps.

## Checks

- Holes were found by shape and again by brightness at every cell of each
  punched row. The readings agree, with a wide gap: holes at least 183,
  blank cells at most 42.
- PNG and JPEG give the same matrix. They are the same scan, so this checks
  the decoder, not the scan.
- All seven block lengths, and the table at 0800, match the punched rows.
- Row counts across the eight stitch seams come from the perforations. Film
  lost or repeated in whole index periods would not show.
- **Row 472 was retouched in the scan**: five holes just below a seam (columns
  12, 15, 18, 19, 20) sit in pasted dark patches. Its word, `049C` at 0977,
  should be checked against the film.

## Repeat

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python decode.py scan/pi-m_perfolenta.jpg holes.txt
python3 export.py
python3 analyse.py
```
