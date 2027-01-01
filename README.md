# PI-M punched tape

[Отчёт на русском](REPORT.ru.md)

A complete reading and disassembly of a program tape for a Soviet **Электроника С5**
(Elektronika S5) computer, most likely a С5-12. The program is
punched in 70 mm film and measures inputs, compares results with limits and records them.

- The tape reading, the disassembly and the table of test steps are ours.
- What the routines do is described in [ALGORITHM.md](ALGORITHM.md), **based on an
  independent review by Leo**.

**PI-M probably means Р1-М**, the measurement and control unit in
УСК-6 aircraft ground test equipment. A [textbook diagram](references/usk6/173-179.pdf#page=4)
names it in a system using С5-12 and punched tape. A [second source](references/usk6/394.webp)
describes the output card. Its first six columns fit the recorder's
single mark followed by five setup readings. [Evidence, limitations and card map](references/USK6.md).

A matching program list, a used card, a photo of the ФСМ reader or the
resident ROM could help identify this specific tape and its host.

| File | Content |
| --- | --- |
| `holes.txt` | Every tape row, blank ones included, as 22 columns (`1` = hole) |
| `records.txt` | Punched rows only, split into 6 + 16 columns, with the 16 in hex |
| `memory.txt` | The words from the seven load blocks, by address |
| `memory.bin`, `rows.bin` | The same as binary: words from 0800, big endian; and punched rows as 3 bytes each |
| `asm/soviet.asm` | The code in the mnemonics of the 1979 manual |
| `asm/modern.asm` | The same code in the modern assembly language of Leo's S5 handbook |
| `listing.txt` | Instructions with byte PCs, XM words, film rows and resident call notes |
| `steps.txt` | The numbered test steps |
| `ALGORITHM.md` | What each routine does, based on Leo's work |
| `check_overlays.py` | Runs the routines and compares them with that description |
| [card.py](card.py) | Decode BB writes from a slot 14 trace into candidate card columns |
| [check_reader.py](check_reader.py) | [Reader and arithmetic tests](references/READER.md) against four patents and a worked tape frame |
| [check_usk6.py](check_usk6.py) | Tests step 351 bounds, percentage arithmetic, search exits and dispatch constraints |
| [check_card.py](check_card.py) | Test the УСК-6 layout, fault marks and all 4096 column masks |
| [check_commands.py](check_commands.py) | Tests task banks, a period loader, branch masks, Q15 flags and setting widths |
| [check_s5.py](check_s5.py) | Checks С5-12 port use, ROM offsets, XM mapping and variable input signals |
| [check_reconstruction.py](check_reconstruction.py) | Tests RAM placement, dispatch, shared XM and the retouched shift |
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
- Read from one stitched scan of 1064 x 29256 pixels.
- 22 columns; three rows per film perforation; a round index hole every 15 rows.
- 1461 rows from the title to the final full row, 969 punched, 5310 holes.
- Rows 43 and 1460 are fully punched and frame the program.
- Columns 1-6 hold a code and columns 7-22 a 16-bit value, most significant bit first.
- Rows 70-488 hold seven load blocks, 350 words. Each has a length (high byte),
  an address, then words whose prefixes alternate `1.1..1` and `1.1.1.`.
- The first block, at 0800, lists the address and length of the other six.
- Rows 494-1449 are a setup group and 38 numbered test steps (0010 to 0490).
  Column code 74 (octal) carries the step number in decimal digits.
  Each step ends in `44:0001` (first three) or `00:0020` (remaining 35).
  [Reader experiments](references/READER.md) explain why step boundaries
  and the 15-row physical index must be tracked separately.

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
- The 16 registers occupy bytes 0000-001F. The evidence for 0020
  comes from the recorder. Of 23 common bases in the 128-word RAM model,
  only 0020 reproduces the expected exchanges with the original call operands.
  See the [placement test](references/mpss/RECONSTRUCTION.md#where-the-overlays-run).
- Block 08F0 stores two readings at 0018 and 001A, then uses registers RC and RD.
  On the С5 these are the same cells.
- The [С5-12 factory description](references/s5-12/manual.md) matches
  all seven directly addressed ports. The output selector is ЦВых1,
  the sample handshake uses ЦВХ3, and the recorder programs timer A
  high stage first and polls C.
- The code is coherent: `0691 F7EE` counts R9 down and loops, `0614 0612`
  negates, `0DC1 00D0 0D70 00D0` divides, then multiplies.

The [code also fits the С5-11](ALGORITHM.md#the-computer). The УСК-6 documentation favors the С5-12.

## The program

The table at 0800 lists six routines, numbers 1, 2, 7, 9, 13 and 14: scan inputs,
output a setting or check its status, measure a ratio or difference, take samples or
compare with a limit, look for a failure, and record results. They are run by a
main program at 1000-1282, which **is not on the tape**.
[ALGORITHM.md](ALGORITHM.md) describes each one.

## The test steps

After a setup group come 38 steps, numbered in decimal. They are data for the main
program, so the meaning of most codes is unknown. The codes below are octal, the values
hex unless marked otherwise. The patterns are facts; the last column is our interpretation.

| Steps | Pattern | Looks like |
| --- | --- | --- |
| 10-30 | code 24 is 0001, 0001, 0800 | |
| 40-190 | bits 14-12 of code 30 go 0 to 7, then 7 to 0 | a switch stepped up and down through eight positions |
| 200-270 | bits 10-8 of code 30 go 7 to 0 | a second switch with eight positions |
| 351 | seven parts numbered 1 to 7; codes 04 and 10 hold, in decimal, 1 and 501, 1 and 1901, 1000 and 6000 (four times), 1000 and 1100 | seven checks with a lower and an upper limit |
| 400-420 | code 20 is 0811, 0821, 0821 | |
| 430-460 | code 21 is 0010, 0020, 0030, 0030, then the same plus 1 | a line switched on after selection |
| 470-490 | code 24 is 4000, then 2000 plus 12, 2000 or 4000 decimal | a value set to three levels |

- Every step from 40 on ends with code 00, value 0020, probably an end mark.
- Codes 51 and 52 also alternate in the load blocks. Pairing them in order
  after loading gives 53 pairs. **Only one directly selects a loaded overlay**
  by the low nibble of the first word. Setup rows 515–516 give `F801 0331`,
  which would scan five inputs into the first five cells read by routine 14.
  All 49 pairs in the numbered steps select empty slots under that rule.
  See the [counts and interpretation](references/mpss/RECONSTRUCTION.md#what-51-and-52-can-tell-us).

[The УСК-6 operating sequence](references/USK6.md#operating-sequence)
describes program input through ФСМ and an operator starting the punch
after a successful check. None of the 583 post-load data words can
select slots 2, 7 or 14 unchanged by low nibble. A resident-built call
to 14 fits this sequence. The actual trigger remains unknown.

The [production and modernization records](references/usk6/history.md)
support reading «Поверка» as verification of the measuring equipment.
[ГК-473Б](references/usk6/397.webp) is a lead for external wiring and
test procedures.

## Checks

[The factory documentation, 1978 command book, 1980 monograph and 20 journal texts](references/README.md)
supply an independent [hardware comparison](references/HARDWARE.md).
All ten external entry addresses fit in ROM chips DS1 and DS2 under
type 1 addressing. An unshifted, always-visible 4K expansion at zero
would put tape data over every entry. The actual XM interface is unknown.

The [1978 instruction manual and debugger papers](references/COMMANDS.md)
also constrain the task number. Only task 0 aliases the two readings to
RC and RD. Task 7 is the only other complete register bank clear of every
loaded overlay. A period byte loader fits this arrangement in simulation.

[Two МПСС articles](references/mpss/README.md) are available as scanned pages
and edited Russian texts with inline figures and editorial notes. The 1987
article inspired the repeatable overlay traces and first-divergence experiments.
Neither article identifies the host ROM.

- Holes were found by shape and again by brightness at every cell of each
  punched row. The readings agree, with a wide gap: holes at least 183,
  blank cells at most 42.
- PNG and JPEG give the same matrix. They are the same scan, so this checks
  the decoder, not the scan.
- All seven block lengths, and the table at 0800, match the punched rows.
- Row counts across the eight stitch seams come from the perforations. Film
  lost or repeated in whole index periods would not show.
- Both assembly files assemble back to exactly the words on the tape.
- `asm/modern.asm` agrees with Leo's own listing in every instruction and operand.
- **Row 472 was retouched in the scan**: five holes just below a seam (columns
  12, 15, 18, 19, 20) sit in pasted dark patches. Its word, `049C` at 0977,
  should be checked against the film. The code supports it: the word completes
  a "take the top four bits" sequence that also occurs in block 0920.
- `check_overlays.py`: 2400 random runs of the routines agree with ALGORITHM.md.
- `check_diagnostics.py`: 12 repeatable fixtures cover all 21 resident call
  sites. Ordered exchanges catch selector and timer changes invisible in final results.
- `check_reconstruction.py` tests all 16 shift counts at `0977` and runs the
  overlays in sequence with shared XM. It also checks [signed overflow
  and zero counts](ALGORITHM.md#9-block-0920-take-samples-or-compare-with-a-limit).
  All changes are in memory.

## Repeat

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python decode.py scan/pi-m_perfolenta.jpg holes.txt
python3 export.py
python3 analyse.py
python3 disasm.py
python3 asm.py
python3 check_overlays.py
python3 check_diagnostics.py
python3 check_reconstruction.py
python3 check_s5.py
python3 check_commands.py
python3 check_card.py
python3 check_usk6.py
python3 check_reader.py
python3 diagnose_overlays.py trace --case record-results | python3 card.py
python3 diagnose_overlays.py check
python3 references/check_sources.py
python3 references/mpss/check_references.py
```

## License

The scripts, reports, decoded data tables and assembly files are distributed under
[GPL v3](LICENSE). This does not cover the original program recorded on the tape,
whose authors are unknown, the archived publications or Leo's own documents.
The manual and journal scans, transcriptions and source-derived figures under
`references` retain their original rights and are outside the GPL grant.
