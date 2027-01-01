# What a reader model has to preserve

Run [check_reader.py](../check_reader.py) from the repository root after
[decode.py](../decode.py). The inputs are the film rows, the textbook example
and the actual overlay instructions. Prefixes below are octal, payloads and
XM addresses hexadecimal, physical rows decimal. The patents supply comparison
designs. None identifies this film, its reader wiring or the resident code.

## 1. Treat writes as events

[SU 1119030, p. 3](rostov/SU1119030A1.pdf#page=3) and
[SU 1132280, fig. 1](rostov/SU1132280A1.pdf#page=6) route a row by its
register address. To test that interpretation, start an empty bank after
each 74 label and overwrite the cell selected by each six-bit prefix with
the 16-bit payload. Ignore blank spacing and the label itself. Compare
exact sequences of bank snapshots, always including the final state.

| Representation | Distinct bodies among 38 steps |
|---|---:|
| All writes in order | 28 |
| Final bank alone | 20 |
| Also sample after each 52 | 27 |
| Also sample after each 52 and 44 | 28 |
| Sample after each 02 and at end | 28 |

Every body changes a previously written value. In 0200–0270 the variable
30 setting is overwritten by 3400 before the end. In 0070 and 0160 the
only difference is the leading 02:1028 in 0070. It has already disappeared
by 52. Of the 19 prefixes, only 02 as a single extra sampling trigger
preserves all 28 distinctions in this corpus. With 52 already sampled,
either 02 or 44 suffices. This measures information loss, without assigning
a physical strobe. Keep the ordered writes for replay. Also keep load mode
separate, where 51 and 52 alternate over successive memory words.

## 2. Delimiters and reset candidates

The [reset and stop sequence](rostov/1119030.md) suggests looking for
commands bracketing each measurement. The last punched row before the next
74 or the final full row gives an exact delimiter pair in rows 494–1449.

| Steps | End record | Count | Occurrences elsewhere in this region |
|---|---|---:|---:|
| 0010–0030 | 44:0001 | 3 | 0 |
| 0040–0490 | 00:0020 | 35 | 0 |

The first body records are 02:1028 × 33, 00:0820 × 3, 44:0100 at 0160
and 02:1008 at 0430. Payload bit 5 occurs in 36 starts and also in 35
ends. Even the whole 02:1028 record occurs six more times inside 0351.
Use 74 and the two exact endings as independent checks. Do not insert
a reset at 0160 or translate the endings to hardware STOP instructions.
[SU 1275472](rostov/1275472.md) illustrates why the distinction matters.
Its launch pulse precedes the stop of program fetch.

## 3. Correction, acceptance and repeated observations

[SU 1275472, fig. 4](rostov/SU1275472A1.pdf#page=8) measures a reference
through the same path. Slot 7 reads E940, issues A904, waits, then reads
E940 again under the resident-call model. The same exchange occurs for zero
and nonzero samples. With R6 bit 4 set, XM 091A subtracts the corrected
second reading from the first. For example, 80 and 40 give 40, as do
160 and 120. Moving only the second sample up by four changes the answer
to 36. We tested 2,001 first readings from −4000 through 4000 in steps
of four, three common offsets and two reference offsets. The ratio path
at 090D fails the same invariance test. A reference switch is plausible.
The calls alone cannot distinguish it from selection of a second channel
by external hardware. The [command checks](COMMANDS.md) already exclude
direct addressing of two channels of one С5-121 by these two words.

Slot 9 subtracts the limit at 095D and branches on positive at 095E.
For the four distinct [hypothetical 0351 intervals](USK6.md), the result
is 1000 at all eight endpoints and 2000 one unit outside. This differs
from the strict inequalities in [fig. 10.28](rum1970/254.webp) and from
the one-sided «не менее» example in SU 1275472. The normal-range formula
is |X − N| ≤ H. The signed overflow path still needs the actual branch
semantics. No percentage grade or confidence is returned by this comparison.

The [textbook](rum1970/262.webp) votes on three results.
[SU 1132280](rostov/1132280.md) counts time on each side and can terminate
early. Slot 13 with markers 1000, 2000, 1000 exits via 1282 on the middle
failure. A majority decision would accept. Any such voting or change of range
would need additional logic outside this search.

## 4. Labels and the seven groups inside 0351

[SU 1656557, fig. 10](rostov/SU1656557A1.pdf#page=12) separates parameter,
range selection and word position. On film, interpreting each nibble of
74 as a decimal digit gives 0010–0270 by tens, 0351, then 0400–0490 by
tens. The sole nonzero units digit is at row 1134. There is no 0352.
In contrast, payload 03E8 is binary 1000 and contains a nondecimal digit.

Between 0351 and its terminal 00:0020 there are seven groups of eleven
punched records with identical prefix order. The 52 rows are 1146, 1160,
1174, 1188, 1202, 1216 and 1230. Each group has 51:0343 and 52:0000.

| Group | 45 | 20 | 04 and 10 as unsigned integers |
|---|---|---|---|
| 1 | 0100 | 0FFD | 1–501 |
| 2 | 0200 | 0EED | 1–1901 |
| 3 | 0300 | 0DDD | 1000–6000 |
| 4 | 0400 | 0CCD | 1000–6000 |
| 5 | 0500 | 0BBD | 1000–6000 |
| 6 | 0600 | 0AAD | 1000–6000 |
| 7 | 0700 | 099D | 1000–1100 |

Index a replay by label **and** occurrence. The two middle nibbles of
20 fall together while 45 advances. Neither a decimal step increment nor
an increment of the units digit describes the groups. Their physical
spacing is 14 rows. The patent's ROM addressing cannot be copied literally.
The order alone does not establish automatic range selection.

## 5. Physical index versus logical frame

Reprojecting the 99 edge marks through the same stitch fits as the data
puts the nearest rows at −11, 4, …, 1459. Maximum displacement from those
rows is 0.212 row to three decimals. The first mark precedes row zero.
All 15 residues occur among the 38 labels. Only one of 37 successive gaps
is divisible by 15, the 30 rows from 0270 to 0351.

As a positive control the [transcribed example](rum1970/control.md) decodes
to frame 9, two seconds and nominal code 222. Its first track has two
blanks, twelve holes and a blank. No one of the 22 columns has that pattern
in either direction anywhere in rows 494–1459. Thus even a permutation of
tracks cannot embed that format directly with consecutive physical rows
and punched ones. This test leaves open other timing uses of the edge marks,
inverted signals, skipped rows and decoding by the resident.
