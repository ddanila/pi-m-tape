# Review notes: OCR errors, print anomalies and interpretation limits

The scan is the authority for what was printed, not necessarily for technical
truth. Clean readings should preserve a printed anomaly with a note rather
than silently “repair” it to a plausible value. This is a targeted technical
review, not a claim that every reference, schematic pin or sentence is error-free.

## 1984 №2, pp.49–51

### A likely original printing error: “18 слов”

On p.51, right column, the BASIC compiler's size is printed as **18 слов**.
The scan visibly contains no `К` after 18. This is not merely an OCR omission.
Eighteen words is implausible for the described compiler; nearby components
are measured in thousands of words. A missing `К` is a plausible explanation,
but **18К слов is not established by this source**. Retain the printed value
and mark the unit/size as unresolved; do not use it to identify a ROM image.

### Configuration wording needs care

Page 51 says РСАП is intended for complexes equipped with АСВВ21 and ПДО,
then describes a minimal paper-tape configuration without a disk. Page 50
defines ПДО as disk servicing. This is an apparent ambiguity in how the
requirements are stated, not proof that the paper-tape configuration requires
a disk. Keep the two configurations distinct; a separate manual is needed
to resolve which modules are mandatory in each.

### OCR and units

- The p.49 author is **Ю. А. Маслеников**; preserve the spelling seen in the
  scan rather than the earlier OCR's corrupted surname.
  Fresh Qwen adds a second `н` (Масленников), including in the bibliography;
  fluent model output is not necessarily a faithful transcription.
- The family/model names are **С5** and **С5-21М**, not `СБ`, `€5` or `CPI`.
- On p.50 the package sizes are in **words**: АСВВ21 1К, ДС80 2К, ДС81 3К,
  arithmetic package 3К, ДОС 8К and ПДО 2К. The file-size limit is **64 Кбайт**,
  not 64К words. These are bibliographic specifications, not PI-M measurements.
- The p.51 paper-tape РСАП is **6К слов**. A mere shared use of paper tape
  does not establish compatibility with PI-M's film or record encoding.

## 1987 №2, pp.14–17

### The article was initially cut short

It ends on **p.17**, not p.16. Page 17 contains the operator-language example,
deployment account and bibliography. The original batch's “boundary guard”
was actually part of the article. Its old selection metadata is retained as
evidence, while the adopted article includes all four pages.

### The operator example uses 2030, not 2080

On p.17 the first directive reads `НД 30 2000 2030 КД К-0001`; the first
batch OCR read the endpoint as `2080`. The prose also says data are copied
from `2000` through `2030` and execution stops at `2030`. This is an OCR
error, not a reason to change the article's example. These directives belong
to the diagnostic operator language, **not** PI-M's tape-step encoding.

The second printed directive contains **two successive `КД` tokens**. This may
be a printing error or an unexplained language detail; the clean edition retains
both with a note. No parser should be specified from this example alone.
Fresh Qwen silently removes the second `КД`; that apparent cleanup is rejected.

### Small characters and figure anomalies

- The p.16 terminal example's damaged cycle number is transcribed `0048`, with
  `0045` retained as an alternate reading in the note. Probe contacts include
  `0509`, `3001` and `1503`; early OCR produced `0508`, `3071` and `1508`.
  The damaged `5170`/`8170` and `3203`/`3303` readings are also flagged inline.
  None of these numbers is used as an emulator fixture.
- Figure 3 labels D16 **ЛИ1** but draws an inverted output. Preserve this
  label/symbol discrepancy; do not silently infer another component type.
- The field after `3006` in figure 3 appears to be `1XXX`; `XXXX` remains a
  possible reading. The model's function-code semantics are not supplied.
  The first two function codes also have an `8`/`B` ambiguity: earlier readings
  give `0812`/`0814`, fresh Qwen gives `0B12`/`0B14`. Neither spelling is used
  as executable input. Qwen needed its pipeline's repetition-penalty retry on
  this column and still changes “внешними” to “высшими” in the prose.
- Bibliography item 3 ends **9–21**, not `9–11`; its printed title has
  **compex**, likely a missing `l` in *complex*. The edition marks it explicitly.
- The historical contact line reads **Илье Залмановичу**, apartment **182**;
  the old OCR's personal name and apartment number were wrong.

### The system roles are different

The controller is **С5-02** (p.15); the machine under test is **С5-21М**.
Do not treat the former as an alternative spelling of the latter or conclude
that PI-M used either. The article distinguishes address/data modeling
(«Эмулятор АД») from exchange-control modeling («Эмулятор УС»).

### Limits of the claims

- The reported detection delay of **0…3 exchange cycles** (p.16) is an
  empirical statement about the authors' machine and specially designed test
  programs. It is not a general guarantee for arbitrary code or our emulator.
- The authors explicitly say single-stepping does **not** detect dynamic
  faults; dynamic mode uses repeated at-speed runs and observations of parts
  of a program. Our logical trace comparison is not equivalent to that mode.
- Component-level diagnosis requires the actual connectivity model and probe
  observations. An instruction-level mismatch cannot name a faulty chip.
- The **28К байт** program size and **3…15 min** search time on p.17 do not
  identify PI-M's host ROM or establish performance on another machine.

## Diagram policy

Readable redrawings preserve the explanatory structure of figures 1–4, not
physical wiring or timing. Connections that are ambiguous in the scan must
remain explicitly qualified. Figure 3's numeric records describe circuit
elements; they are neither С5 machine code nor a PI-M tape-format specification.
No executable hardware model is generated from an uncertain OCR reading.

## Fresh OCR is supporting evidence, not a vote on truth

Thirteen article-only column crops were read with the local `manual-ocr` pipeline:
Qwen3-VL 8B, GLM-OCR, Unlimited-OCR, PP-OCRv5 and Tesseract Russian.
The generated consensus and review queues are retained under `fresh-ocr/`, but
the readable editions are edited against the scans, not published consensus dumps.
Model finish status is recorded in `fresh-ocr.json`; `length` outputs remain
`runaway.txt` and are excluded by the quorum reporter. The original, noisier
full-page/two-column readings are retained separately under `ocr/`.
All 65 model attempts are archived: 62 complete readings and three token-limit
outputs. Completion is not an accuracy claim.

Qwen generally produces much more readable prose in this sample, yet misspells
Маслеников; GLM introduces grammatical and numerical errors. Unlimited's p.50,
p.15 and p.16 right-column runs reach the token limit. Agreement and fluent prose alone are
not sufficient grounds for changing a printed number, name or schematic.

On diagnostic p.16, Qwen changes the preliminary conclusion about **исправности**
to **неисправности**, and **приостанавливается** to **присутствует** in the
single-step description. Both are rejected against the scan. These are semantic
errors, not cosmetic spelling differences; the cleaned prose does not inherit them.
