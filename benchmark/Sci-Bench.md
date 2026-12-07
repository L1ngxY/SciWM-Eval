# Sci-Bench

Sci-Bench implements the evaluation protocol in Sections 5 and 7 of [SciWM-Eval: Qualifying World Models for Scientific Discovery](../paper/SciWM-Eval-2026-12-07.pdf). Use the [qualification rubric and reporting template](SciWM-Eval.md) to interpret the gates.

| Track | Data and results | Evaluation unit |
| --- | --- | --- |
| 1 · Source-Anchored Evidence | [177 evidence packets](atlas-corpus-177/README.md) and [paper results](atlas-corpus-177/reported/atlas-summary.json) | 177 corpus records, 855 page-located excerpts, and 2,529 judgments across 17 criteria |
| 2 · Controlled Diagnostic | [Task descriptions and data](discovery-data/README.md) · [D1–D2 results](discovery-data/generated/simulation-results.json) · [D3 results](discovery-data/generated/emps-results.json) | D1 and D2 each use 600 synthetic worlds split 360/120/120 by seed. D3 fits on 5,000 EMPS rows and tests on the following 5,001. |

## Track 1 · Source-Anchored Evidence

Each packet contains a claim-level question, excerpts indexed by one-based PDF page and bounding box, and 14 or 17 applicable conditions. The single-round schema-constrained evaluator returns a short judgment with evidence IDs for each condition. The scoring script validates references to the supplied excerpts before applying conjunctive gates.

Of the 177 packets, 125 contain standard excerpts and 52 contain limited outcome excerpts. In the recorded run, 99 support the candidate definition and one supports all six requirements for discovery qualification (AMASE, WM-085). These judgments are conditional on packet coverage. The [archived coarse ledger](../data/README.md) supplies the separate 1,062-entry historical comparison in Table 9.

The released run keeps its original request IDs and reference numbers. Join on `study_id` or the `WM-xxx` part of a request ID to look up the current reference number in [references.csv](../data/references.csv).

## Track 2 · Controlled Diagnostic

| Task | Test | Reported result |
| --- | --- | --- |
| D1 · Mechanism recovery | Cross random or disagreement-guided interventions with frozen or updated weights. | Recovery reaches 79.2% and 87.5% with updates and 0% with frozen weights. Passive holdout RMSE ties at 0.437. |
| D2 · Selection and validation | Score the selected candidate on the screening measurements and on independent measurements across candidate pools of 8, 32, and 128. | Reused screening measurements yield higher false acceptance and increasing selection optimism. |
| D3 · Physical holdout | Compare mean, linear state-and-force, and linear plus Coulomb velocity-sign models on EMPS. | The chronological holdout RMSEs are 0.423, 0.105, and 0.029. The comparison measures predictive utility in one record. |

## Reproduce the reported analyses

Run from the repository root with Python 3.11 or later. NumPy is required for the Track 2 fit.

~~~bash
python scripts/run-atlas-deepseek.py --validate-only
python scripts/run-paper-evidence-pilot.py report-atlas --data benchmark/atlas-corpus-177 --responses benchmark/atlas-corpus-177/reported/responses.jsonl --output results/scibench-track1
python scripts/run-discovery-benchmark.py --output-dir results/scibench-track2
python scripts/recompute-sensitivity.py --output-dir results/archived-baseline
~~~

These commands validate the Track 1 packets, rebuild the report from saved responses, and rerun Track 2 and the archived baseline locally.

