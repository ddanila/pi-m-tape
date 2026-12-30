# PI-M punched tape

Full reading of a program tape punched in 70 mm film, from one stitched scan
(1064 x 29256 pixels, supplied as PNG and JPEG).

| File | Content |
| --- | --- |
| `holes.txt` | Every tape row, blank ones included, as 22 columns (`1` = hole) |
| `records.txt` | Punched rows only, split into 6 + 16 columns, with the 16 in hex |
| `memory.txt` | The words from the seven load blocks, by address |
| `scan/` | JPEG, leader photo and checksums; the 60 MB PNG stays local |

## Leader

Handwritten:

> НАЧАЛО ПРОГРАММЫ / PI-M / Поверка PI-M / „ПОВЕРКА“ / ЗАВ. N 34803860688 / ЛЕНТА 1/1

("Start of program PI-M, PI-M verification, serial no. 34803860688, tape 1 of 1".)
The scan and a photo of the film (`scan/leader-photo.jpg`) read the same.
Below are a smudged triangular stamp, unreadable, and a diamond stamp with "6".
Rows 0-10 are a title in dots: `|PI-M|`.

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
- Rows 494-1449 are short command groups, many repeated with one value
  stepping (0010, 0020, ...). They look like test steps. Their meaning is unknown.

## Related tape

A photo of another film tape (`scan/m-19-photo.jpg`) shows the dot title
`|M-19|` in the same frame, followed by a full row, so it uses the same format.
The owner says it is Soviet. Whether M-19 names the machine, the device under
test or just the program is unknown. The photo shows too little to decode.

The machine and its instruction set are not identified.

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
```
