# МПСС: readable working references for PI-M

Start with the **edited text**, not the PDFs or raw OCR:

| Article | Working edition | Figures |
| --- | --- | --- |
| 1984 №2, pp.49–51 — Стандартное резидентное программное обеспечение микроЭВМ «Электроника С5» | [Full readable Russian text](1984-2-s5-resident/article.md) | Editorial software hierarchy, inline Mermaid |
| 1987 №2, pp.14–17 — Программное обеспечение комплекса функционального диагностирования микроЭВМ «Электроника С5-21М» | [Full readable Russian text](1987-2-s5-diagnostics/article.md) | [Four text/Mermaid redrawings](1987-2-s5-diagnostics/diagrams.md), pin table and numeric records |

The editions remove broken line wrapping and neighboring articles, restore
paragraphs/lists, and retain the bibliography and worked examples. Editorial
additions are identified. Uncertain readings and probable printing errors remain
visible rather than being silently normalized to something plausible.

- [REVIEW.md](REVIEW.md): print anomalies, OCR corrections and unresolved details.
- [RECONSTRUCTION.md](RECONSTRUCTION.md): evidence ledger, resident-call comparison,
  runnable diagnostic workflow and the limits of applying С5-21М material to PI-M.

## Actual adoption, not only an archive

The resident-software article supplies names, hierarchy, configuration distinctions
and concrete archival leads. It **does not** publish the missing host ROM's ABI.
The diagnostic article supplies the model-versus-observation method now used by
[`diagnose_overlays.py`](../../diagnose_overlays.py): repeatable cases, register and
logical event traces, and first-divergence reports for in-memory mutations.

The example mutation at tape word `0977` tests a consequence of changing the
shift count; it does not resolve the retouched scan optically. All decoded tape
files and the existing С5-11/12 hypothesis remain unchanged.

## Provenance layers

Each article directory contains:

- `article.md`: the primary, readable working edition; edit this after checking a scan.
- `scans.pdf`: lossless page selection from the user's local magazine archive;
  the old searchable layer is not the authoritative transcription.
- `source.json`: original-file hashes, printed/scan/PDF page mapping and archived
  input hashes. `original-selection.json` retains the earlier batch's metadata,
  including its mistaken classification of diagnostic p.17 as a boundary guard.
- `ocr/` and `ocr-draft.md`: untouched earlier OCR and metadata, including neighboring
  material. These are provenance, **not** the working editions.
- `fresh-ocr/`: independent article-only crop readings, run metadata, quorum drafts
  and unresolved-token queues. Crop coordinates and image hashes allow reproduction
  from the locally retained rendered pages without committing duplicate crop images.
- `fresh-ocr.json`: model/server hashes, finish-status ledger, `manual-ocr` revision
  and script hashes, and hashes of the exported raw files.

No source-derived transcription or redraw claims to be an authoritative service
manual. The review queue is an automated aid, not a certificate of correctness;
an empty queue would not prove technical truth, and remaining entries do not mean
that the readable edition blindly accepted the anchor model.

## Fresh local OCR

The local `manual-ocr` workflow runs five independent model families on 13
article-only columns (5 + 8): **Qwen3-VL 8B, GLM-OCR, Unlimited-OCR, PP-OCRv5,
Tesseract (`rus`)**. All processing is local. No expected names, numeric values or
interpretations are supplied to the recognition prompts. Token-limit runs are
preserved as `runaway.txt`, excluded from voting and listed as `length` in the
manifest. Better prose is not proof of better numerical accuracy.
This adoption retains **65 attempts: 62 completed readings and three excluded
token-limit outputs**, plus the human-readable corrections and uncertainty notes.
`quorum.json` records the anchor: normally Qwen, otherwise the first completed
reading in PP-OCR/GLM/Tesseract/Unlimited order. A truncated model never anchors
or votes in the consensus.

The retained local run is `manual-ocr/runs/pi-m-mpss-20270101-v2`. The first run
was superseded after discovering clipped right-column endings. Fresh crops were
checked before rerunning; only v2 is exported here. Tesseract needs the archive's
Russian language data; its initial missing-language-data invocation produced no
reading, and was rerun with the correct `TESSDATA_PREFIX`.

Reproduce from the repository root, using a **new** run directory and the model
servers configured as described in the sibling `manual-ocr/README.md`. `prepare`
requires that repository's Python environment (Pillow); `export` requires all five
attempts per crop and a `server-models.json` containing the actual server-weight
hashes. It refuses to overwrite an existing export.

```sh
OCR=../manual-ocr
RUN="$OCR/runs/pi-m-mpss-new"
INDEX="$HOME/Downloads/MPSS-index"
"$OCR/.venv/bin/python" references/mpss/ocr_articles.py prepare --manual-ocr "$OCR" --runs "$RUN" --index "$INDEX"
for ENGINE in qwen8 glm uocr ppocr tesseract; do
  TESSDATA_PREFIX="$INDEX/tessdata" "$OCR/.venv/bin/python" references/mpss/ocr_articles.py read --manual-ocr "$OCR" --runs "$RUN" --engine "$ENGINE"
done
```

`import_articles.py` documents the original page selection and raw-file import;
it also refuses to overwrite existing article directories. It needs PyMuPDF and
the user's original local MPSS index and magazine archive. Reproduction of the
recognition run needs those local inputs and model weights; repository integrity
and the diagnostic checks do not.

## Checks

From the repository root, no OCR models or extra packages required:

```sh
python3 references/mpss/check_references.py
python3 check_overlays.py
python3 check_diagnostics.py
python3 diagnose_overlays.py check
```

The reference check verifies archived hashes, page/crop mappings, model completion
records and local links. It is not a semantic OCR accuracy test. Mermaid source is
readable as text and rendered by GitHub; the pin table also works without Mermaid.

## Rights

Scans, transcriptions and source-derived figures retain their original rights;
the repository's GPL does not relicense the magazine material. They were adopted
from copies supplied by the user, not fetched from an external archive. New code
and original project analysis follow the repository license.
