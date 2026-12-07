# SciWM-Eval single-round Atlas pilot

## Run one Atlas evaluation per claim

The single-round package uses three concrete claims from ATLAS, PSE and FNO. Each claim includes all six qualification elements and the relevant claim gates. The six short development questions below remain available for calibrating evidence extraction.

```powershell
python scripts/run-paper-evidence-pilot.py build --papers '../wm_of science/papers/core' --output benchmark/paper-evidence-pilot/generated
python scripts/run-paper-evidence-pilot.py prepare-atlas --data benchmark/paper-evidence-pilot/generated --output benchmark/paper-evidence-pilot/atlas-round
```

Give the model one request per row of `atlas-round/requests.jsonl`. Image paths are relative to `atlas-round/`. Send the text and the images together. In an external runner, retain the request ID and write one line per model answer:

```json
{"id":"<request ID>","checks":[{"id":"<condition ID>","status":"supported","evidence_ids":["<evidence ID>"],"reason":"<one sentence from the supplied evidence>"}]}
```

Return every requested condition. Use `supported`, `contradicted`, or `insufficient`. A supported or contradicted condition needs a citation. If evidence does not permit a decision, return insufficient and explain what the packet leaves open. If you already have an Ollama endpoint running, the same input can be sent with the included adapter in a single mode:

```powershell
python scripts/run-paper-evidence-pilot.py run --data benchmark/paper-evidence-pilot/atlas-round --output benchmark/paper-evidence-pilot/atlas-round/responses.jsonl --modes vision --model YOUR_LOCAL_MODEL
python scripts/run-paper-evidence-pilot.py report-atlas --data benchmark/paper-evidence-pilot/atlas-round --responses benchmark/paper-evidence-pilot/atlas-round/responses.jsonl --output benchmark/paper-evidence-pilot/atlas-round/results
```

The report step runs on CPU and reads no reference labels. It writes:

- `atlas-conditions.csv` for each condition and each claim, including its cited evidence and the model's reason. The numeric value is 1 when supported, 0 when contradicted, and blank when insufficient.
- `atlas-claims.csv` for the four F/I/M/D operation statuses, claim-gate statuses, full discovery qualification, and the conditions that remain unmet. Gates outside the selected scope are `not_evaluated`.
- `atlas-summary.json` for the counts of each result and how often each qualification condition was unmet.

`rubric.json` fixes the mapping from checks to claim gates. Each gate requires all its conditions, and full qualification requires the six elements. A condition with insufficient evidence remains distinct from contradiction. There is no weighted total, accuracy or confidence calculation in this round. Treat counts as descriptive results for the supplied cases and evidence.

## Short development questions

This six-item development pilot tests a model's ability to apply claim-specific checks to evidence selected from three original papers. The pilot judgments are single-pass drafts. Check scope, the acceptable evidence sets and inter-rater agreement before constructing an independent test release.

| Paper | Questions |
| --- | --- |
| ATLAS | Does the experiment's outcome drive candidate-model training? What relative benefit does the Q-learning structure-recovery panel report? |
| PSE | Which representative equation has lower EMPS prediction error in Figure 5? Does the evaluation establish a prospectively discovered physical law? |
| FNO | Does the reported operator predict future vorticity on a finer grid? Which grid is used in training and which in evaluation? |

## From paper to item

1. Freeze a paper version and choose a concrete claim. Record the claim family and the conditions that jointly decide it. Match each condition to the manuscript's current Atlas criteria. A narrow numerical claim can test one evidence condition without establishing the full discovery qualification.
2. Add the relevant original evidence to `plan.json`, including any passage that limits the claim. Each locator uses a one-based physical PDF page and a crop `[left, top, right, bottom]` in PDF points. Label each crop as text or image. Check excerpts manually for broken equations, truncated rows, confusing panel labels, or mixed columns. Pair items from a paper with the same evidence pool so that the input does not reveal the intended answer through evidence selection.
3. Annotate each check independently. Allowed outcomes are supported, insufficient, or contradicted. Preserve the exact proof bundle as one or more acceptable sets of evidence IDs. Freeze the adjudicated version before model evaluation.

The build exports `items.jsonl` (claim, criteria, IDs only), `evidence.jsonl` (original excerpts, page locations, and image filenames), `images/` (cropped original panels), `reference.jsonl` (draft answers held out of the prompt), and `sources.jsonl` (source URL, PDF path, and SHA-256). Agent output is one structured judgment for each check, with its cited evidence. The runner forms the prompt from the items and evidence files alone.

## Build the questions without a model

```powershell
python scripts/run-paper-evidence-pilot.py build --papers '../wm_of science/papers/core' --output benchmark/paper-evidence-pilot/generated
```

Building requires PyMuPDF and the pinned PDFs. It works on CPU and makes no local or remote model calls. Share the items, evidence, images and source manifest together. Keep the reference answers with the evaluator.

The two evidence views use the same text and captions. The layout of the package also preserves original figures for a later vision run. For each item, the adjudicator records the acceptable citation sets so an evaluator can measure both condition accuracy and grounding. The pilot tests individual evidence conditions. Full qualification requires a separate item covering all six elements in the manuscript.
