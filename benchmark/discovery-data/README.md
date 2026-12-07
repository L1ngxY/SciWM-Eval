# Sci-Bench Track 2 · Controlled Diagnostic

Track 2 tests mechanism recovery, separated validation, and physical holdout prediction. Section 7.3 of the [paper](../../paper/SciWM-Eval-2026-12-07.pdf) reports these tasks. D1 and D2 each split 600 synthetic worlds by seed into 360 training, 120 development, and 120 test worlds.

## Diagnostic tasks

| ID | Question and intervention | Comparison and outcomes |
| --- | --- | --- |
| D1 | At the same query budget, do informative experiment selection and evidence-driven updating improve simulated mechanism recovery? | Cross random versus disagreement-guided interventions with frozen versus feedback-updated candidate weights. Use identical worlds, matched query noise, and a common holdout response panel. Report recovery, held-out RMSE, and paired differences by world. Compare with the observational holdout, where candidate mechanisms have identical predictions. |
| D2 | Does reusing selection data make an apparently promising candidate look better than it is? | Select the best candidate on a noisy candidate screen, then score the same candidate on independent measurements. Report paired optimism and false acceptance against the simulator's true utility threshold. Vary candidate-set size while holding repeats per candidate fixed. |
| D3 | Does a physically motivated friction term improve acceleration prediction on real electromechanical measurements? | Fit a mean baseline, a linear state/force model, and the same model with a velocity-sign term using the first 5,000 rows. Report RMSE on the remaining 5,001 rows, inspecting measured and predicted acceleration. The result applies to the held-out segment and tests predictive utility of a candidate term. A single supplied record cannot adjudicate whether the inferred mechanism is uniquely correct. |

[D1–D2 simulation results](generated/simulation-results.json) · [D3 EMPS results](generated/emps-results.json) · [D3 holdout predictions](generated/emps-holdout-predictions.csv) · [Data manifest](generated/manifest.json)

## Supporting development items

The real-study files below support claim-pair calibration and draft-label scoring. [Track 1](../atlas-corpus-177/README.md) provides the frozen packet-grounded audit reported in the manuscript.

- `real-development.json` contains draft claim pairs anchored to primary publications. These items are suitable for rubric calibration. They are not independently adjudicated test labels.
- The builder exports `real-development.jsonl`, with claim, group, and evidence IDs separate from `real-development-reference.jsonl`, which carries draft verdicts, acceptable evidence sets, and the decisive condition. The shared evidence packets store source URLs, locators, and factual paraphrases.
- `source-queue.jsonl` places each of the 177 frozen literature records in a development or unassigned pool. The historical labels are excluded. Verify source identity and publication version before sampling, then group related studies and versions by system family before allocating a split. The unassigned pool has no reference answers.
- Each future test record should carry the study version, system family, claim origin (`author_claim`, `faithful_restatement`, or `expert_contrast`), verbatim claim locator where applicable, applicable conditions, per-condition status (`supported`, `contradicted`, `insufficient`, `unreported`, or `not_applicable`), acceptable sets of evidence IDs, and adjudication provenance. Evidence IDs should resolve to a section, figure, table, appendix item, or primary data file. For unsupported items, the decisive condition distinguishes incomplete evidence from contrary evidence.

Start with a 20-study calibration round across symbolic recovery, mechanism discrimination, physical experiments, and monitoring. Two annotators work independently from the same frozen packet. Preserve both judgments, resolve disagreements with a third domain reviewer, and publish pre-adjudication agreement and the unresolved count. As a planning target, aim for 80 independently sourced system families and 240–320 real claims, subject to the pilot's agreement, class counts, and annotation cost. Keep the four manuscript exemplars in development. Include explicit positive, insufficient, and contradictory items, and report natural and expert-written claims separately. Split by system family, then reserve later studies outside the legacy corpus for a transfer test. Keep reference answers out of inference inputs. Report uncertainty by resampling system families rather than individual claims.

## Running the delivered data experiments

From the repository root, using Python with NumPy for the EMPS fit:

```sh
python scripts/run-discovery-benchmark.py --output-dir results/scibench-track2
python scripts/run-discovery-benchmark.py --score benchmark/discovery-data/generated/real-development-reference.jsonl PREDICTIONS.jsonl
```

Each prediction is a JSON object with `id`, `verdict` (`supported`, `insufficient`, or `contradicted`), and `evidence_ids` (an array of evidence IDs). Provide one prediction per item. For submission, use only the public item and evidence files. Draft-label scores are development diagnostics. Measuring evaluator accuracy would require an independently adjudicated test set.

D1–D2 are synthetic controlled experiments. The builder exports compressed JSON Lines with row-level observations and reference outcomes, provenance and configuration in `manifest.json`, and aggregate results in `simulation-results.json`. These are public reproducibility data with answers. Simulation train/dev/test partitions are by world seed and measure generalization to held-out parameter draws from the same generator. D1 compares a fixed high-disagreement schedule with a random schedule. In this family, the action maximizing predicted variance is independent of the current weights, while feedback changes the estimated mechanism. D2 gives screening and validation the same measurement count and evaluates false acceptance against known simulated utility.

D3 uses the unchanged EMPS measurements distributed with [PSE](https://github.com/intell-sci-comput/PSE/blob/main/data/emps/emps.csv), identified by Git blob `7055d8de53ae193c9860c69f3e5630a51f0a54f2`. Credit Janot, Gautier and Brunot's [EMPS experimental benchmark](https://www.nonlinearbenchmark.org/benchmarks/emps) and Ruan et al.'s [preprocessed release](https://doi.org/10.1038/s43588-025-00904-8). The source CSV is headerless with position, velocity, acceleration and force in that order. Use the supplied derivative estimates as provided by PSE. The train/test split is a row-order holdout in that processed record. The earlier portion alone is used for fitting, and the preprocessing upstream of this split is inherited. The builder exports every holdout prediction and the fit summary. Before a public dataset release, check reuse terms for the underlying measurements separately from the upstream software license.
