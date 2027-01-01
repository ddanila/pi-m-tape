# PI-M, Р1-М and the УСК-6 card

The strongest identification for the [film](../README.md#leader) is a
**verification program for the Р1-М measurement and control unit** in
the УСК-6 family of aircraft ground test equipment. The inscription
«Поверка PI-M» would then name the instrument being verified. It need
not name an aircraft subsystem. Keep PI-M as the transcription and
search for Р1-М, Р-1М and P1-M as well.

## Evidence for the identification

- [Ипполитов, Кучевский and Юдин, 2011, pp. 173–177](usk6/mk.md)
  describe the МК-9.12 mobile complex. Its АКРС stations share УСК-6.
  Page 175 explicitly names the Электроника С5-12 and punched-tape
  programs. [Figure 5.3](usk6/173-177.pdf#page=4) places Р1-М inside
  УСК with the operator panel and two switching networks. The surrounding
  paragraph even uses the spelling PI-M. This links the name, processor,
  medium and function in a single source.
- [The МиГ-29Б book, §8.3, pp. 392–395](usk6/card.md) describes the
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

[Page 177](usk6/173-177.pdf#page=5) names ФСМ and ПК-80 alongside the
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

The first case is attractive because the 79 memory words form one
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

## Evidence still needed

The most discriminating finds would be a **формуляр МК** listing program
numbers (p. 176), a verification procedure naming the film or its serial,
a filled card with the **ШК2.317.013** decoding template and tables
(p. 394), or the resident ROM. A photo of the ФСМ head with a scale could
test the track count independently.
