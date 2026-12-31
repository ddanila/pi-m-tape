# PI-M punched tape

[Отчёт на русском](REPORT.ru.md)

A complete reading and disassembly of a Soviet program tape. Help is welcome
with the open questions: what PI-M is, which system it belonged to, and what
the resident program at 1000-1282 looked like.

What the routines do is described in [ALGORITHM.md](ALGORITHM.md), **based on an
independent review by Leo**. The reading of the tape and the disassembly are ours.

Full reading of a program tape for a Soviet **Электроника С5** (Elektronika S5)
computer, punched in 70 mm film, from one stitched scan
(1064 x 29256 pixels, supplied as PNG and JPEG).

| File | Content |
| --- | --- |
| `holes.txt` | Every tape row, blank ones included, as 22 columns (`1` = hole) |
| `records.txt` | Punched rows only, split into 6 + 16 columns, with the 16 in hex |
| `memory.txt` | The words from the seven load blocks, by address |
| `memory.bin`, `rows.bin` | The same as binary: words from 0800, big endian; and punched rows as 3 bytes each |
| `asm/soviet.asm` | The code in the mnemonics of the 1979 manual |
| `asm/modern.asm` | The same code in modern-style assembly |
| `listing.txt` | The same code with each instruction explained |
| `steps.txt` | The numbered test steps |
| `ALGORITHM.md` | What each routine does, based on Leo's work |
| `check_overlays.py` | Runs the routines and compares them with that description |
| `scan/` | JPEG scan, photos and checksums; the 60 MB PNG is not in the repository |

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

## The machine: Электроника С5

The load blocks are machine code for the Электроника С5 family. The source is
the 1979 programming manual, «Микро-ЭВМ семейства "Электроника С5". Инструкция
по программированию», from [this archive](http://www.leningrad.su/files/c5-2200.rar)
(`C5-2200 PRG.djvu`). Evidence:

- The 318 code words decode as valid instructions, except two zero words that
  pad blocks 0880 and 08F0 to an even length.
- Every jump and call inside a block lands on an instruction.
- Register 0 is the program counter, E and F are jumps forward and back with a
  result mask, and call saves the return address in a register, as in the manual.
- The 16 registers occupy bytes 0000-001F. The code runs from 0020, just after.
- Block 08F0 stores two readings at 0018 and 001A, then uses registers 12 and 13.
  On the С5 these are the same cells.
- Device addresses such as EF7C and FF78 are in the manual's I/O range, E000 up.
- The code is coherent: `0691 F7EE` counts R9 down and loops, `0614 0612`
  negates, `0DC1 00D0 0D70 00D0` divides, then multiplies.

Leo narrows the model to the С5-12 or С5-11; the reasons, and our check of them
against the 1979 manual, are in [ALGORITHM.md](ALGORITHM.md#the-computer).

## The program

- The table at 0800 holds six overlays, entries 1, 2, 7, 9, 13 and 14. Two
  absolute calls show that entry 14 runs at 0020; the rest contain no such call,
  so 0020 is assumed for them.
- They take parameters in R6 and R7 and exit to 1000, 1276, 127E or 1282. They
  also call 1042, 106C, 1072, 1090, 10A4 and 10B8. **That resident program is
  not on the tape**, so what those routines do is inferred only from use.
- Following Leo's analysis, they scan inputs (1), output a setting or check
  its status (2), measure a ratio or difference (7), take samples or compare with
  a limit (9), look for a failure (13) and record results (14). EFE0-EFE6 is
  the computer's own timer.
- In the test steps, codes 51 and 52 (octal) probably load R6 and R7, as they
  mark the first and second word of each pair in the load blocks. The last hex
  digit of the first word then chooses the routine: `F801 0331` in the setup
  group fits entry 1 exactly (Leo). The same reading of the words with code 20,
  such as 0FFD, is doubtful; see ALGORITHM.md.
- Steps contain round numbers (03E8 = 1000, 1770 = 6000) and a value that rises
  and falls over steps 40-190. With "поверка" on the leader, this looks like the
  verification of a measuring system. What PI-M is remains unknown.

## Checks

- Holes were found by shape and again by brightness at every cell of each
  punched row. The readings agree, with a wide gap: holes at least 183,
  blank cells at most 42.
- PNG and JPEG give the same matrix. They are the same scan, so this checks
  the decoder, not the scan.
- All seven block lengths, and the table at 0800, match the punched rows.
- Row counts across the eight stitch seams come from the perforations. Film
  lost or repeated in whole index periods would not show.
- Both assembly files assemble back to exactly the words on the tape.
- **Row 472 was retouched in the scan**: five holes just below a seam (columns
  12, 15, 18, 19, 20) sit in pasted dark patches. Its word, `049C` at 0977,
  should be checked against the film. The code supports it: the word completes
  a "take the top four bits of R7" sequence. Leo points out that block 0920 has
  the same three steps for R1.
- `check_overlays.py`: 2400 random runs of the routines agree with ALGORITHM.md.

## Repeat

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python decode.py scan/pi-m_perfolenta.jpg holes.txt
python3 export.py
python3 analyse.py
python3 disasm.py
python3 asm.py
python3 check_overlays.py
```
