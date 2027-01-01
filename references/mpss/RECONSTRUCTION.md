# What the two MPSS articles change for PI-M

## Conclusion

They improve the investigation and its diagnostics, but do **not** recover the
missing resident program or identify the PI-M instrument. No tape word, hole,
assembly listing, load address or device identification is changed by this adoption.

The tape's С5-11/С5-12 attribution remains a reasoned hypothesis from Leo's
review, not a result of these articles. Their detailed software and diagnostic
systems concern **С5-21М**. Sharing the С5 family name is not an ABI match.

## Evidence ledger

| Source | What it actually establishes | Application here | What remains unknown |
| --- | --- | --- | --- |
| 1984, p.49 | Resident dispatch, autonomous I/O and an assembler could be supplied in ROM as well as on paper tape | A ROM-resident host plus separately loaded programs is historically plausible | Which resident program, if any, PI-M used |
| 1984, p.49 | Output-tape compatibility with the ROM-order/documentation system was a design requirement | Reference 7 is a specific lead for format documentation | It does not specify PI-M's 22 columns, 70-mm film, prefix codes, parity or checksum |
| 1984, p.50 | АСВВ21 is relocatable in both program and working memory; ДС80/ДС81 build on it | Search for these named packages and their interfaces, not an anonymous “С5 OS” | Their entry addresses and register conventions are not published here |
| 1984, p.51 | РСАП has a loader and separately translated tasks; the paper-tape configuration is distinguished from the disk configuration | Useful vocabulary for an archival search | Not evidence for this tape's overlay table or the meaning of its step codes |
| 1987, pp.14–15 | Reference values come from mathematical models; address/data and exchange-control models are separate | Keep the semantic oracle separate from execution and make resident-call assumptions visible | We do not have the PI-M host ROM or a physical С5 bus trace |
| 1987, p.16 | Diagnose the first differing exchange, then work backward through dependencies | Added first-divergence reports for repeatable logical overlay traces | Logical event indices are **not** hardware cycles; no gate/pin localization is claimed |
| 1987, p.17 | Operator-directed repeat/stop/register inspection supplements automatic diagnosis | Added named repeatable fixtures, register snapshots and in-memory word overrides | The article's operator language is not reconstructed or confused with PI-M's step format |

## Where the overlays run

The [1984 article, p.50](1984-2-s5-resident/scans.pdf#page=2) distinguishes
relocation of program text from placement of working storage. This suggests
a test for PI-M. Move the code, keep the register file, XM, device addresses
and resident entries fixed, and compare the exchanges with the independent
algorithm in [check_overlays.py](../../check_overlays.py).

In the 128-word model, the first 32 bytes hold registers and the largest
overlay occupies 180 bytes. This leaves 23 possible even common bases,
0020 through 004C inclusive. Five overlays pass their fixtures unchanged
at every base. Overlay 14 has four absolute local call operands:

| Operand XM word | Film row | Target byte address | Saved return | Use |
| --- | ---: | --- | --- | --- |
| 0826 | 123 | 005E | RC | Record the initial marker |
| 082C | 129 | 004A | RA | Walk the fixed XM range |
| 0832 | 135 | 004A | RA | Walk the variable range |
| 083A | 143 | 005E | RC | Record the current XM word |

Only 11 bases place both targets on instruction boundaries. Of these,
**only 0020** matches the unmodified recorder fixture within 10,000 emulator
steps. At that base the relative loop branch at 083D also lands at 004A.
Adding the change in base to just those four operands restores the expected
behavior at all 23 placements. This constrains the recorder's execution
address if loaded verbatim. It does not show that the absent loader performed
relocation, or that the other five routines had to start at the same address.

## What 51 and 52 can tell us

The setup and test records reuse the octal prefixes of the load words.
[check_reconstruction.py](../../check_reconstruction.py) pairs each 51
with the next 52 in the same group, without assuming that either prefix
means “execute”. Counts and slot numbers below are decimal.

| Words | Occurrences | Low nibble as slot | Table at 0800 |
| --- | ---: | ---: | --- |
| F801 0331 | 1 | 1 | 0880 |
| 014B 0000 | 1 | 11 | empty |
| 0DAC 0000 | 1 | 12 | empty |
| 0000 0000 | 1 | 0 | empty |
| 400A 0000 | 3 | 10 | empty |
| 001A 0000 | 8 | 10 | empty |
| 0143 0000 | 24 | 3 | empty |
| 0343 0000 | 14 | 3 | empty |

Of 53 pairs, 31 have no intervening punched record. The other 22 enclose
code 20 alone (11), codes 40/04/10/20 (7), or codes 14/21 (4). A reader
requiring adjacent records would miss these. All 49 pairs in the numbered
steps have a zero second word and select slot 3 or 10. A future host dump
should be checked for how it handles these two slots and whether it buffers
intervening records. The tape cannot distinguish resident commands from
other uses of the same prefixes.

### Testing connections through XM

The following experiments reset CPU state between overlays and retain XM.
Only the setup pair is taken from the film. The host sequence, readings
and other commands are test inputs.

- Rows 515–516 supply F801 0331. Overlay 1 selects inputs with FF78 values
  7F, BF, DF, EF, F7 and fills 0331–0335. These are exactly the first five
  of the 21 fixed cells that overlay 14 reads. Decoding the BB writes
  recovers their low 12 bits. Distinct test values at 0345 and 0346 check
  the boundary between the fixed and optional ranges.
- Overlay 2 sets bit 11 on a status mismatch. This is also the bit that
  selects scaling on output. Starting with XM[0010] = 0003, a status check
  followed by output from the same cell sends 0003 for status 1000 and
  0C00 for the other three masked statuses. Whether the host actually
  reuses that cell is unknown.
- Overlay 7 subtracts 0080 from 0100. Overlay 9 compares the result with
  0040. A limit of 0040 gives mark 1000 and overlay 13 exits at 127E.
  Reducing the limit to 003F gives 2000 and exit 1282. Sending either raw
  mark through overlay 14 produces the same E000. The pass/fail distinction
  survives in XM and the exit address, but cannot be read from that BB item.

## Resident-call comparison

The tape evidence and existing interpretation are in [ALGORITHM.md](../../ALGORITHM.md).
The articles contain no address table matching the following calls:

| PI-M address, hex | Existing interpretation | Article comparison |
| --- | --- | --- |
| `10B8` / `10A4` | Load / store one word of XM | АСВВ21 documents general I/O services, not these XM accessors |
| `106C` / `1090` | Read / write the device selected by R3 | Broadly consistent with resident I/O; no matching entry address or register ABI |
| `1042` / `1072` | Command / probable wait | No published match; “wait” remains an interpretation |
| `1000`, `1276`, `127E`, `1282` | Continuation/status/pass/fail exits | No published match to ДС80 or ДС81 |

The observed addresses cannot be matched to the published package sizes:
relocatable software has no unique address signature. In particular, do not
rename the missing host “АСВВ21” or replace the current stand-ins with guessed
С5-21М conventions. XM's physical implementation remains unknown.

## Checking the first wrong exchange

The [1987 article, pp.15–17](1987-2-s5-diagnostics/scans.pdf#page=2)
compares expected and observed address/data pairs, then works back toward the
cause. Here the reference algorithm predicts ordered XM accesses, device
selectors, commands, the probable wait, control writes, timer programming,
polls and exits. Poll counts come from the deterministic stand-ins. Register
aliases such as the two writes to RC and RD are internal RAM events.
The full trace also records an implicit `port-pre-read` before each of
the [six direct I/O stores](../COMMANDS.md). Its value is unknown. It
consumes no scripted poll and has no separate logical exchange.

All 21 resident call sites are annotated in [listing.txt](../../listing.txt)
and [modern.asm](../../asm/modern.asm). The fixtures exercise every site
and check that R2 points just past its two-word call. Register dependencies
also restrict a future replacement for the stand-ins. For example, after
the read at 0893, overlay 1 shifts RA to get B1. After the write at 0853,
overlay 14 immediately uses R3 at the control cell and for the timer.
The inferred behavior requires these values to be available on return.

A selector experiment illustrates why final results alone are insufficient:

```sh
python3 diagnose_overlays.py compare --case ratio --patch 08F5=E941
```

This comparison exits 1. Changing the operand at film row 274 selects E941
instead of E940. Both runs receive the same synthetic reading and calculate
the same ratio. The first wrong exchange is the read called from 08F6
(row 275, runtime PC 002C). Schema 2 reports the changed word's row in
`patch_rows` and the issuing instruction in `first_exchange_difference.origin`.
The two may differ. JSON numeric fields are decimal. The regression tests
also vary A904, the recorder timer and the B1B5 control word.

## Running the diagnostics

[diagnose_overlays.py](../../diagnose_overlays.py) instruments the existing
emulator rather than introducing a second unverified CPU implementation.
It records instruction boundaries, register/condition state, modeled data
reads/writes, resident-call boundaries, XM accesses and exits. Resident/device
services remain explicitly marked stand-ins. An instruction records both the
byte-addressed runtime PC and the word-addressed tape location.

[diagnostic_cases.json](../../diagnostic_cases.json) contains 12 synthetic,
deterministic fixtures covering all six overlays and the main status, ratio,
sampling and comparison branches. These are **not** claimed to be recovered
real instrument readings or a replay of all 38 tape steps. Unknown step codes
still prevent that replay.

From the repository root:

```sh
python3 check_overlays.py
python3 check_diagnostics.py
python3 check_reconstruction.py
python3 diagnose_overlays.py check
python3 diagnose_overlays.py trace --case failure-outside-window --output /tmp/pi-m-trace.json
python3 diagnose_overlays.py compare --case failure-outside-window --patch 0977=049B --output /tmp/pi-m-difference.json
```

The final command intentionally exits **1** for a detected difference. JSON
reports record the input memory, fixture and emulator hashes. Existing output
files are never overwritten. Overrides affect only the selected in-memory
overlay; the source tape files remain unchanged.

### Retouched row 472: a useful, limited experiment

The recorded word at tape address `0977` is `049C` (`R9 >>= 12`) at runtime
byte PC `002E`. The scan retouching is an existing uncertainty, not a discovery
from either magazine article.

The reconstruction test varies the low nibble of 049C over all 16 possible
shift counts. It puts a failure immediately beyond the intended search
window and checks the actual XM read addresses as well as the exit. Only
a shift of 12 extracts the intended count for every nonzero high nibble
of R7. This assumes the window interpretation and the other 12 opcode bits.

The synthetic `failure-outside-window` fixture puts three passing marks inside
the requested interval and a failing mark immediately beyond it. With `049C`,
overlay 13 examines three entries and exits at `127E`. Replacing it **only in
RAM** by `049B` (`R9 >>= 11`) doubles the count, reads the extra failing entry
at XM `0013`, and exits at `1282`.

The new report identifies the first changed instruction at `0977`/`002E` and
the first changed external event (an extra XM read instead of the expected
exit). This shows that the fixture can distinguish these two interpretations.
It is **not optical evidence** that the film contains `049C`, and `049B` is a
synthetic mutation, not a newly observed candidate reading. The film still
needs direct inspection.

## Follow-up sources

References 3 and 4 are now [available with the other 1978–79 papers](../README.md).
The [hardware comparison](../HARDWARE.md) also uses the С5-12 factory
manual. The direct peripheral names are independently supported. The
resident call meanings are still hypotheses.

### Remaining archival targets

The 1984 article's bibliography supplies specific leads:

1. Reference 7: Л. Г. Любич, А. Е. Скворцов, А. В. Шебаршин,
   «Автоматизированная система документирования разработок и заказа БИС ПЗУ
   микроЭВМ», *Электронная техника*, серия 3, 1978, вып.3, pp.43–47.
   Best lead for the referenced tape-format/control conventions.
2. Reference 8: *МикроЭВМ «Электроника С5» и их применение*, edited by
   В. М. Пролейко, Советское радио, 1980. Seek device/ROM interface details.

These are bibliographic leads transcribed from the supplied article, not claims
that the cited documents have been located or read. A recovered PI-M ROM dump,
its program documentation, or a hardware capture would be much stronger
evidence than another family-level overview.
