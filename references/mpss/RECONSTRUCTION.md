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

## Concrete diagnostic adoption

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

## Next archival targets, not already consulted sources

The 1984 article's bibliography supplies specific leads:

1. Reference 7: Л. Г. Любич, А. Е. Скворцов, А. В. Шебаршин,
   «Автоматизированная система документирования разработок и заказа БИС ПЗУ
   микроЭВМ», *Электронная техника*, серия 3, 1978, вып.3, pp.43–47.
   Best lead for the referenced tape-format/control conventions.
2. Reference 3: «Принципы создания программного обеспечения микроЭВМ
   семейства “Электроника С5”», *Электронная промышленность*, 1978, вып.5,
   pp.35–36; and reference 4, Ю. А. Маслеников, «Развитие программного
   обеспечения микроЭВМ “Электроника С5”», 1979, вып.11–12, pp.108–114.
   Earlier-family software context may be closer to С5-11/12.
3. Reference 8: *МикроЭВМ «Электроника С5» и их применение*, edited by
   В. М. Пролейко, Советское радио, 1980. Seek device/ROM interface details.

These are bibliographic leads transcribed from the supplied article, not claims
that the cited documents have been located or read. A recovered PI-M ROM dump,
its program documentation, or a hardware capture would be much stronger
evidence than another family-level overview.
