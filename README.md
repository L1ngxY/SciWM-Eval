# SciWM-Eval

**Qualifying World Models for Scientific Discovery**

面向科学发现的世界模型资格判定、证据审计与双赛道基准。SciWM-Eval 从科学状态和动力学或响应算子出发，检查模型针对什么发现对象、引导何种行动、如何依据返回证据更新模型，以及怎样通过分离验证支撑发现主张。

[Paper (PDF)](paper/SciWM-Eval-2026-12-07.pdf) · [Sci-Bench](benchmark/Sci-Bench.md) · [Evaluation protocol](benchmark/SciWM-Eval.md) · [Corpus and data](data/README.md) · [Thematic index](data/THEMATIC-INDEX.md) · [References](REFERENCES.md) · [BibTeX](data/references.bib)

SciWM-Eval defines a two-stage qualification framework and applies it through four comparative case studies and **Sci-Bench**, a two-track benchmark for assessing scientific-discovery evidence. The Discovery-Capability Atlas records the operations that the evidence supports and the scope of each claim.

## Sci-Bench

| Track | Benchmark | Results |
| --- | --- | --- |
| 1 · [Source-Anchored Evidence](benchmark/atlas-corpus-177/README.md) | 177 questions, 855 page-located excerpts, and 2,529 judgments across 17 criteria | 99 studies meet the candidate definition and one (AMASE, WM-085) meets all six discovery requirements in the reported packet audit. [Summary](benchmark/atlas-corpus-177/reported/atlas-summary.json) |
| 2 · [Controlled Diagnostic](benchmark/discovery-data/README.md) | D1 mechanism recovery, D2 separated validation, and D3 chronological holdout on 10,001 EMPS measurements | [Simulation results](benchmark/discovery-data/generated/simulation-results.json) · [EMPS results](benchmark/discovery-data/generated/emps-results.json) |

The [reproduction guide](benchmark/Sci-Bench.md#reproduce-the-reported-analyses) rebuilds the Track 1 report from saved responses and reruns Track 2 and the archived baseline locally.

## Overview

- [Qualification](#qualification)
- [Modeling approaches](#modeling-approaches)
- [Discovery-Capability Atlas](#discovery-capability-atlas)
- [Corpus and archived audit](#corpus-and-archived-audit)
- [Comparative case studies](#comparative-case-studies)
- [Archived corpus baseline](#archived-corpus-baseline)
- [Discussion and design principles](#discussion-and-design-principles)
- [Repository layout](#repository-layout)
- [Citation and release status](#citation-and-release-status)

## Qualification

A candidate represents a **scientific state** and implements a **dynamics or response operator** for at least one evaluated scientific query. Discovery qualification adds four linked elements for a concrete claim.

1. A named discovery object.
2. A model-guided scientific action or inference.
3. An evidence loop that updates named model content.
4. Separated, domain-appropriate validation of the resulting claim.

[![Two-stage qualification and claim evaluation](figures/02-system-qualification.png)](figures/02-system-qualification.png)

## Modeling approaches

The [modeling component framework](benchmark/SciWM-Eval.md#2-record-the-model-components) identifies eight inspectable elements spanning state, operators, priors, interventions, hypotheses, uncertainty, revision, and validation. It connects predictive surrogates, symbolic recovery, perturbation models, digital twins, autonomous laboratories, and scientific agents. See the [field genealogy](figures/01-field-genealogy.png) and [mechanism evidence tests](figures/03-mechanism-evidence-tests.png).

## Discovery-Capability Atlas

The Atlas records four categorical operations: **forward modeling**, **intervention extrapolation**, **mechanism recovery**, and **discovery utility**. It adds three descriptors for source-level assessment: discovery object, update target, and loop type. Six claim gates specify what evidence each scientific claim requires. The [evaluation protocol](benchmark/SciWM-Eval.md) includes the gate criteria and a reusable reporting template. See also the [update-target figure](figures/04-update-targets.png).

## Corpus and archived audit

The 2026-09-19 freeze contains **177 publication records** (WM-001 through WM-177) and **1,062 record–gate entries**. The evidence-directed sample includes empirical systems, methodological evaluations, conceptual papers, and perspectives. Of the gate entries, 378 across 63 records use generic inherited audit descriptions. The [data guide](data/README.md) covers interpretation, provenance, and joins. Appendix A groups the 177 records into [eight research themes](data/THEMATIC-INDEX.md). The paper cites 22 additional sources for context.

## Comparative case studies

| Case | What the source supports | Scope of the evidence |
| --- | --- | --- |
| [PSE · WM-031](REFERENCES.md#ref-8) | Symbolic equation recovery within a defined expression grammar | Retrospective benchmarks delimit the recovered equations and evaluated conditions |
| [ATLAS · WM-021](REFERENCES.md#ref-12) | Active hypothesis discrimination and ensemble revision | Validation uses simulated agents and known ground truth |
| [A-Lab · WM-092](REFERENCES.md#ref-13) | Adaptive synthesis and phase confirmation under physical feedback | Product-level novelty and separation of selection and confirmation remain open |
| [Biodiversity twin · WM-068](REFERENCES.md#ref-11) | Continuous monitoring and updated species-distribution predictions | Held-out tests support predictive claims within the monitored setting |

[![Evidence pathways across the four comparative cases](figures/05-case-evidence-pathways.png)](figures/05-case-evidence-pathways.png)

Across the cases, candidate prioritization calls for separated validation of the selected object. Informative interventions discriminate between explanations or reduce uncertainty that matters to the next decision. The feedback target determines what the loop establishes, and the validation test follows the discovery object. See Section 6 of the [paper](paper/SciWM-Eval-2026-12-07.pdf).

## Archived corpus baseline

| Claim family | Positive archived labels | Share |
| --- | ---: | ---: |
| Forward modeling | 149 / 177 | 84.2% |
| Intervention modeling | 117 / 177 | 66.1% |
| Mechanism modeling | 27 / 177 | 15.3% |
| Digital-twin status | 12 / 20 applicable | 60.0% |
| Discovery utility | 107 / 177 | 60.5% |
| Prospective discovery | 9 / 177 | 5.1% |

Claim families overlap. Counts reflect historical labels in this corpus. The four source-level interpretations retain their original archived labels for these calculations. The [sensitivity results](data/composition-sensitivity.csv) report the nested subsets of 177, 160, 158, and 155 records.

Run the corpus checks and reproduce the tables with Python 3.10+ and its standard library.

~~~bash
python scripts/recompute-sensitivity.py
python scripts/recompute-sensitivity.py --output-dir results
~~~

## Discussion and design principles

Specify the discovery object and update target, use discriminating interventions for intervention and mechanism claims, state the support boundary and uncertainty, insulate final validation from candidate generation and selection, and retain an auditable evidence trail. See Section 8 of the [paper](paper/SciWM-Eval-2026-12-07.pdf).

## Repository layout

| Path | Contents |
| --- | --- |
| [paper/](paper/README.md) | Manuscript PDF and buildable LaTeX source |
| [figures/](figures/README.md) | Seven previews matching the manuscript |
| [benchmark/](benchmark/Sci-Bench.md) | Sci-Bench packets, diagnostic tasks, reported outputs, and evaluation protocol |
| [data/](data/README.md) | Evidence tables, corpus and thematic indices, bibliography, and computed results |
| [scripts/](scripts/) | Benchmark runners, report generation, corpus checks, and sensitivity analysis |
| [REFERENCES.md](REFERENCES.md) · [CITATIONS.md](CITATIONS.md) | Numbered reference list and entry-level BibTeX |
| [CITATION.cff](CITATION.cff) | Citation metadata for this manuscript snapshot |

## Citation and release status

Cite *SciWM-Eval: Qualifying World Models for Scientific Discovery* (2026-12-07) using the [citation metadata](CITATION.cff). The author roles and affiliations appear in the manuscript’s Contributions section.

Repository organization follows the [EduWM companion repository](https://github.com/wxx827/EduWM).

