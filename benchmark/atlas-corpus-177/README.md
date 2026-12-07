# Sci-Bench Track 1 · Source-Anchored Evidence

This package contains one question per PDF in the frozen 177-study corpus, in
the reference order used for the original experiment. Gaps mark background
references. The frozen IDs retain the 2026-12-05 numbers. Join on the WM study ID
for [current manuscript numbers](../../data/references.csv).
The build checks each PDF's SHA-256 and page count against the verified local index
and checks each citation key against the manuscript's compiled bibliography.

## Use the package

- `question-index.csv` is the reading list. It contains all 177 questions, their
  original reference numbers, paper titles, themes, and evidence-coverage labels.
- `requests.jsonl` is the model input. Each line contains one request ID and chat
  messages with a question, condition IDs, and evidence excerpts. Submit one
  request per paper. A response should carry the same ID and one structured
  judgment per requested condition. Allow enough output tokens for 14–17 short
  judgments (for example 1,600). The package requires no image input.
- `items.jsonl`, `evidence.jsonl`, and `sources.jsonl` separate questions from
  evidence and provenance. Evidence ties to 1-based physical PDF pages, not
  printed journal page numbers. Rectangles enclose the source text block or
  the page used to extract a window.
- `rubric.json` fixes the existing Atlas criteria and gate mapping.
  `response-schema.json` describes the expected model payload; wrap it with the
  request ID when saving responses. `manifest.json` gives the build counts.

The three previously reviewed case questions keep their wording and reuse their
reviewed text excerpts when the indexed PDF digest agrees with the pilot.
The remaining 174 questions use each paper's cited title and its corpus theme
to ask for the strongest specific result supported by that paper. When the
selected excerpts include a recognizable statement of results, the question
points to that statement and its evidence ID for the model to scrutinize.
A title, theme, or quoted author claim sets the scope of a question; the
excerpts provide the evidence. Every question includes the six
qualification conditions and the F/I/M/D and prospective-discovery checks.
Digital-twin checks are also included for studies identified by the source
theme or title. An unchecked gate is reported as `not_evaluated`.

Text excerpts are selected automatically across abstracts, setup, reported
outcomes, updating, validation, limitations and captions when available.
Coverage is explicitly marked as standard PDF excerpts, limited outcome
excerpts, or bibliographic title only. These packets contain excerpts rather
than exhaustively extracted papers, and missing coverage supports an
`insufficient` finding. A contradictory judgment should cite affirmative
evidence of a conflict. Captions are text excerpts; data solely visible in
figures and independently hosted supplements are not captured in this release.
These files contain no historic gate labels, reference answers, or new verdicts.

## Reproduce the manuscript report

The [recorded summary](reported/atlas-summary.json), [claim results](reported/atlas-claims.csv),
[condition results](reported/atlas-conditions.csv), [saved responses](reported/responses.jsonl),
and [run configuration](reported/run-config.json) accompany the 177 packets.
Rebuild the report locally using the [Sci-Bench reproduction commands](../Sci-Bench.md#reproduce-the-reported-analyses).

## Run with DeepSeek-V4.1-Flash

Run the following from a local PowerShell terminal in the SciWM-Eval checkout.
Python 3.11 or later and access to the DeepSeek API are sufficient.

```powershell
python scripts/run-atlas-deepseek.py --validate-only
python scripts/run-atlas-deepseek.py --smoke
python scripts/run-atlas-deepseek.py
```

The first command checks the full corpus offline. The second submits the three
reviewed questions. The third reuses those responses and submits the remaining
174 questions. Enter the API key at the hidden prompt. The script keeps the key
in memory and sends it only as an authorization header over HTTPS.

The API receives the existing question and text excerpts with the per-item
response schema. The runner uses `deepseek-flash` with thinking disabled,
records the returned model identifier and token usage, and checks each
condition ID, status, citation ID, and reason before saving. An interrupted
run can resume with the same command and output directory.

The default output directory is `results/atlas-deepseek`. The `smoke/`
subdirectory contains the three-question report. The full run writes
`responses.jsonl`, `atlas-claims.csv`, `atlas-conditions.csv`, and
`atlas-summary.json` at the top level.

## Build packets with current reference numbers

The builder takes the ordered local source PDFs and their verified `index.csv`
and requires PyMuPDF. [Compile the paper](../../paper/README.md#build-from-source)
to generate `paper/source/main.bbl`, then run from the repository root:

```powershell
python scripts/build-atlas-corpus.py --pdfs PATH_TO_INDEXED_PDFS --bib paper/source/references.bib --renumber --output results/atlas-reindexed
```

`--renumber` assigns current manuscript numbers by citation key. Reindexed
requests have different IDs where bibliography numbers move. Use the frozen
packets and saved responses above for the manuscript report.
