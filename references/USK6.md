# PI-M, Р1-М and the УСК-6 card

The strongest identification for the [film](../README.md#leader) is a
**verification program for the Р1-М measurement and control unit** in
the УСК-6 family of aircraft ground test equipment. The inscription
«Поверка PI-M» would then name the instrument being verified. It need
not name an aircraft subsystem. Keep PI-M as the transcription and
search for Р1-М, Р-1М and P1-M as well.

## Evidence for the identification

- [Ипполитов, Кучевский and Юдин, 2011, pp. 173–179](usk6/mk.md)
  describe the МК-9.12 mobile complex. Its АКРС stations share УСК-6.
  Page 175 explicitly names the Электроника С5-12 and punched-tape
  programs. [Figure 5.3](usk6/173-179.pdf#page=4) places Р1-М inside
  УСК with the operator panel and two switching networks. The surrounding
  paragraph even uses the spelling PI-M. This links the name, processor,
  medium and function in a single source.
- [The МиГ-29Б book, §8.3, pp. 392–397](usk6/card.md) describes the
  related МК-9.12Б. It gives the role of nominal values and tolerances
  on the input tape and a separate output card. [Page 394](usk6/394.webp)
  names Р-1М in the description of a fault mark. It specifies a
  microcomputer without naming the CPU model.
- The [instruction evidence](../ALGORITHM.md#the-computer) alone also
  fits the С5-11. The equipment documentation shifts the balance to
  С5-12. Neither book ties factory number 34803860688 to a specific
  station. The 2011 book compares МК-Т-10 and warns of software
  differences. We cannot assign the film to a particular complex,
  aircraft type or production revision from these similarities.

Figure 5.3 distinguishes **КСЦ**, which switches stimulus generators,
from **КИЦ**, which routes signals to the measurement inputs. This fits
the separation between output and measurement in slots 2, 7 and 9.
The diagram has no device codes. Assigning BA to КСЦ or A904 to КИЦ
would require a wiring list or the routines at 1090 and 1042.
The seven pairs of possible bounds in [step 351](../steps.txt) fit the
purpose of a verification tape. Their units and connection to slot 9
are still unknown.

[Page 177](usk6/173-179.pdf#page=5) names ФСМ and ПК-80 alongside the
tape and card. These are useful search terms. The page supplies no
reader geometry. The [eight-line reader problem](COMMANDS.md#film-measurements-and-timing)
remains for the 22-column film. The 80 columns below belong to the
**output card**.

## Reading the recorder stream

Run from the repository root with Python 3.

```sh
python3 diagnose_overlays.py trace --case record-results | python3 card.py
python3 check_card.py
```

[card.py](../card.py) groups only the writes to BB, through 1090 at XM
0853. The A-tagged transfers carry nonempty groups in bits 0–2, 3–5
and 6–8, in order, at their original bit positions. The E-tagged
transfer contributes bits 9–11 and ends the word. E000 alone therefore
produces a blank. The pause at 086F loads DFFF but jumps past 0853.
It does not send an extra column. The decoder rejects repeated,
out-of-order, mixed or unfinished groups.

The tool shows bit masks and source addresses. The field labels assume
that the first completed word lands in column 1 and that each E group
advances one column. They are hypotheses. The supplied diagnostic fixture
is synthetic and gives just 24 columns. It does not contain real operator
data. The decoder never pads a short trace or discards extra columns.

## Proposed card map

Column numbers are decimal. XM addresses and register values are hex.
The middle column comes from the [original](usk6/394.webp). The last
column is a prediction from [slot 14](../listing.txt).

| Columns | Documented field | Candidate source |
| --- | --- | --- |
| 1 | Card number, rows 0–9 | One bit selected by low nibble of R7 |
| 2–6 | Operating unit number, rows 0–9 | XM 0331–0335 |
| 7–11 | Item number | XM 0336–033A |
| 12–13 | Item type | XM 033B–033C |
| 14–16 | System number | XM 033D–033F |
| 17–18 | Program number | XM 0340–0341 |
| 19–22 | First four date columns | XM 0342–0345 |
| 23 | Last date column | First variable word |
| 24–80 | Results, deviations from nominal | Next 57 variable words |

Two checks support this alignment. At 0820–0825 the program creates a
single mark. Values 0–9 give ten distinct single-bit masks. Values 10
and 11 also survive, while 12–15 give blanks. The code does not enforce
decimal digits. The one setup pair that selects a loaded slot directly,
**F801 0331** at film rows 515–516, scans five D900 values into exactly
the five words proposed for the unit number. A five-digit one-hot input
works unchanged. The film contains no actual D900 readings. A binary
number would need conversion elsewhere.

### The one-column discrepancy

0829 loads **0015 hex = 21**. With the marker this accounts for 22
columns. The manual reserves 23. The two boundaries can coexist if the
first variable word finishes the date. Page 394 gives two ranges for
three date components, so the exact digit split is uncertain.

| Synthetic R6 / R7 | Variable source | Emitted words | Consequence |
| --- | --- | ---: | --- |
| 3A0E / 3463 | 0346–037F | 80 | Column 23 from 0346 and first result from 0347 |
| 3A0E / 0003 | 0000–0039 | 80 | Same stream if the data are copied here |
| 390E / 3473 | 0347–037F | 79 | 57 results alone leave one column unexplained |

The first case is plausible because the 79 memory words form one
contiguous range ending at 037F. Contiguity is optional. No post-load
51/52 pair selects slot 14 directly. The resident might supply an
additional column or use a different format. Keep the tape's 0015 intact.
A caller setting R6 and R7 or a real card would settle this.

### Fault marks

Page 394 assigns row 12 at column 8 to a general fault and at column 15
to a Р-1М fault. Under this alignment their addresses would be **0337**
and **033E**. Slot 2 can OR 0800 into an XM word on a status mismatch
without disturbing its other bits. The test deliberately passes each
address to slot 2. Only bit 11 in the corresponding column changes.
This demonstrates a possible mechanism. Neither the wiring of row 12
to bit 11 nor those calls are established. Bit 11 also controls scaling
when slot 2 reads a setting. Slot 9's two verdicts, 1000 and 2000,
both become blanks when sent directly to BB. A separate transformation
or signal would be necessary to distinguish them on a card.

## Operating sequence

[Pages 178–179](usk6/173-179.pdf#page=6) explicitly identify ФСМ as
the program input device. They describe operator actions during a test,
a possible diagnostic stop, and a separate action to start the punch
after success. Figure 5.4 shows the external setup. It adds no pinout.
These pages describe the ground complex. Applying the same sequence
to its own verification tape is a hypothesis.

Run `python3 check_usk6.py` from the root. The [checks](../check_usk6.py)
use punched data for counts and candidate limits. Register assignments,
sample values, operator actions and the order of calls are experiments.
No reconstructed instruction has been inserted into tape memory.

| Documented action | Tape evidence | What to look for in the resident |
| --- | --- | --- |
| Load from ФСМ before checking | Seven load blocks precede the command data | Reader service and buffering of 6 + 16 bits |
| Operator permits continuation | Some operations wait for hardware | A panel event distinct from the timer and sample-ready polls |
| Compare, possibly stop and diagnose | 9 writes a verdict, 13 searches for 2000 | Code at 1282 using the failed index and the original measurement |
| Successful completion | 13 exits at 127E when a window contains no failure | Logic distinguishing end of a window from end of the program |
| Operator starts the punch | 14 sends groups to BB and exits at 1000 | Card preparation, count, source address and any operator interlock |

**Dispatch constraint.** Among all 583 punched records after the last
load and before the final marker, no 16-bit value ends in hex 2, 7 or E.
If R6 selects by low nibble, no unchanged data word there can invoke
slots 2, 7 or 14. This includes values outside the 51/52 pairs.
A resident can build R6, select by another mechanism or leave routines
unused. This also permits an operator-triggered recorder. It does not
identify a particular button or imply that the punch switch itself
dispatches software.

### What survives a failure

The search at 097C reads through 10B8. At 097E it increments RA
**before** testing the value. The matching branch at 0981 skips the
decrement of R9. With the modeled register preservation and an initial
count of 1–15 the exits therefore have different meanings.

| Exit | RA | R9 | R8 |
| --- | --- | --- | --- |
| 127E | One past the window | 0 | Original low 12 bits of R7 |
| 1282 | One past the first 2000 | Count including that cell | Same caller field |

For seven synthetic verdicts at 0040–0046 the tests cover every subset
of failures. A failure at 0042 leaves RA=0043, R9=5. Searching again
from 0043 with count 4 finds any later failure. Resume only if the
remaining count is positive and the new start fits the eight-bit start
field. A count of zero wraps. R8 stays fixed as the failure moves.
It cannot by itself identify the failing parameter in a multi-cell
window. The textbook's displayed measurement must be available separately
from the verdict. The tape does not identify its source.

### Testing the percentage interpretation

[Page 179](usk6/173-179.pdf#page=7) describes deviation as a percentage
of half the tolerance interval. Assume for this test that the octal
04 and 10 values in [step 351](../steps.txt) are inclusive bounds L and
U, with nominal value at the midpoint C. Define H = (U − L)/2.
Then the signed deviation is 100 × (x − C)/H percent. The source does
not specify rounding, sign encoding or how the nominal value is chosen.

| Step 351 parts | L | U | C | H |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1 | 501 | 251 | 250 |
| 2 | 1 | 1901 | 951 | 950 |
| 3–6 | 1000 | 6000 | 3500 | 2500 |
| 7 | 1000 | 1100 | 1050 | 50 |

Slot 9 can test the corresponding absolute difference without division.
With x, C and H placed in XM 1, 2 and 3, it accepts exactly the interval
from −100% to +100% in 7,512 trials covering every integer inside the
four distinct windows and one outside at either end. The physical units
are unknown. These are comparison operands, not a claim that the ADC
delivers every integer directly.

**Slot 7 cannot directly implement that formula across the full range**
with half-width as divisor. Even supplying a pre-centred second reading,
at either endpoint the Q15 magnitude check forces the quotient to zero.
The next multiply overwrites the division flag. With H=100, offsets
−104, −100, 0, 100 and 104 all produce the same zero for scales 100 and
4000 hex. A doubled divisor and scale can restore the endpoints.
It still gives 103 for an exact 104% in the current truncation model.
The alternate subtraction path never divides. Look for an independent
scale, conversion table or other treatment of the boundary. The ratio
routine may instead serve a different measurement.

### How many results could fit?

Page 179 adds a parameter ordinal to the deviation. Page 394 gives
57 result columns. At 12 independent positions per column the upper
bound is 684 bits. The 38 step labels happen to allow 18 bits each
if each step supplies exactly one result. A fixed two-column pair per
step would require 76 columns. Even using only 38 possible indices and
201 possible whole percentages (−100 through +100), a single independent
12-bit column cannot encode every pair. An implicit index, packing,
fewer recorded parameters or multiple cards remain possible. The seven
subchecks in step 351 are one reason to avoid equating steps and results.
The [decoder](../card.py) therefore retains raw masks.

## Manufacturing and verification

The [production history and modernization sources](usk6/history.md)
connect Р1-М and УСК-6 to the Kizlyar electromechanical plant and a
Rostov design bureau. The Ukrinmash description explicitly mentions
special programs for metrological checks of АКРС equipment. That makes
a self-verification tape plausible. A [2017 audit](usk6/audit.pdf#page=2)
documents later modernization of МК-9.12 equipment. Neither source
establishes that later equipment retained the processor or tape format.

## Evidence still needed

[Page 397](usk6/397.webp) identifies **ГК-473Б** as the manual for
external connections and procedures for МК-9.12Б. This is a verified
citation only. The manual's internal schematics, if any, remain unseen.


The most discriminating finds would be a **формуляр МК** listing program
numbers (p. 176), a verification procedure naming the film or its serial,
a filled card with the **ШК2.317.013** decoding template and tables
(p. 394), or the resident ROM. A photo of the ФСМ head with a scale could
test the track count independently.
