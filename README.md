# SciWM-Eval: World Models for Scientific Discovery

**SciWM-Eval: Qualifying World Models for Scientific Discovery**

**SciWM-Eval：面向科学发现的世界模型资格判定与评测**

SciWM-Eval defines the evidence a world model needs to support a scientific discovery claim. This repository accompanies the research article and provides **Sci-Bench**, a two-track benchmark for source-anchored evidence auditing and controlled diagnostic experiments.

[Paper (PDF)](paper/SciWM-Eval-2026-12-07.pdf) · [Figures](figures/README.md) · [Sci-Bench](benchmark/Sci-Bench.md) · [Data](data/README.md) · [References](REFERENCES.md) · [BibTeX](data/references.bib)

---

## Overview

- [Repository layout](#repository-layout)
- [Qualification and evidence framework](#qualification-and-evidence-framework)
- [Research themes](#research-themes)
  - [Concepts and perspectives](#concepts-and-perspectives)
  - [Dynamics and simulation](#dynamics-and-simulation)
  - [Equation discovery](#equation-discovery)
  - [Causality and perturbations](#causality-and-perturbations)
  - [Digital twins](#digital-twins)
  - [Autonomous experimentation](#autonomous-experimentation)
  - [Molecular and biological design](#molecular-and-biological-design)
  - [Scientific agents](#scientific-agents)
- [Comparative case studies](#comparative-case-studies)
- [Data and evaluation](#data-and-evaluation)
- [Sci-Bench](#sci-bench)
- [Citation](#citation)
- [Contributing](#contributing)

---

## Repository layout

| Path | Contents |
| --- | --- |
| [`paper/`](paper/README.md) | Manuscript PDF and buildable LaTeX source |
| [`figures/`](figures/README.md) | Seven figures in manuscript order |
| [`benchmark/`](benchmark/Sci-Bench.md) | Sci-Bench evidence packets, diagnostics, reported outputs, and evaluation protocol |
| [`data/`](data/README.md) | Machine-readable evidence tables, thematic index, provenance, and bibliography |
| [`scripts/`](scripts/) | Benchmark runners, report generation, and archive checks |
| [`REFERENCES.md`](REFERENCES.md) | Numbered list of the 199 manuscript references |
| [`CITATIONS.md`](CITATIONS.md) · [`CITATION.cff`](CITATION.cff) | BibTeX for individual references and citation metadata for SciWM-Eval |

## Qualification and evidence framework

Stage 1 identifies candidates that represent a **scientific state** and implement a **dynamics or response operator** for an evaluated scientific query. Stage 2 checks four additional elements for the discovery claim.

1. A named discovery object.
2. A model-guided scientific action or inference.
3. An evidence loop that updates named model content.
4. Separated, domain-appropriate validation of the resulting claim.

[![Two-stage qualification and claim evaluation](figures/02-system-qualification.png)](figures/02-system-qualification.png)

The Discovery-Capability Atlas records forward modeling, intervention extrapolation, mechanism recovery, and discovery utility. It also records the discovery object, update target, and loop type. The [evaluation protocol](benchmark/SciWM-Eval.md) defines the six claim gates, eight modeling components, and a reporting template.

## Research themes

The entries below introduce the eight themes in Appendix A. The [complete thematic index](data/THEMATIC-INDEX.md) covers all 177 corpus records with study IDs, manuscript reference numbers, source links, and BibTeX.

### Concepts and perspectives

- **WM-143** From Observation to Insight: Mechanistic World Models and the Quest for Autonomous Discovery · `2026` · [Reference 1](REFERENCES.md#ref-1) · [Paper](<https://doi.org/10.48550/arXiv.2607.12474>) · [BibTeX](CITATIONS.md#cite-posner_observation_2026)
- **WM-146** Nobel Turing Challenge: creating the engine for scientific discovery · `2021` · [Reference 99](REFERENCES.md#ref-99) · [Paper](<https://doi.org/10.1038/s41540-021-00189-3>) · [BibTeX](CITATIONS.md#cite-kitano_nobel_2021)
- **WM-148** Automated Scientific Discovery: From Equation Discovery to Autonomous Discovery Systems · `2026` · [Reference 101](REFERENCES.md#ref-101) · [Paper](<https://doi.org/10.1007/s10994-025-06955-2>) · [BibTeX](CITATIONS.md#cite-kramer_automated_2026)

[All 8 records](data/THEMATIC-INDEX.md#a1-concepts-and-perspectives-8)

### Dynamics and simulation

- **WM-095** Learning nonlinear operators via DeepONet based on the universal approximation theorem of operators · `2021` · [Reference 3](REFERENCES.md#ref-3) · [Paper](<https://doi.org/10.1038/s42256-021-00302-5>) · [BibTeX](CITATIONS.md#cite-lu_learning_2021)
- **WM-096** Fourier Neural Operator for Parametric Partial Differential Equations · `2021` · [Reference 4](REFERENCES.md#ref-4) · [Paper](<https://doi.org/10.48550/arXiv.2010.08895>) · [BibTeX](CITATIONS.md#cite-li_fourier_2021)
- **WM-049** PDEBench: An Extensive Benchmark for Scientific Machine Learning · `2022` · [Reference 61](REFERENCES.md#ref-61) · [Paper](<https://doi.org/10.52202/068431-0117>) · [BibTeX](CITATIONS.md#cite-takamoto_pdebench_2022)

[All 26 records](data/THEMATIC-INDEX.md#a2-dynamics-and-simulation-26)

### Equation discovery

- **WM-093** Discovering governing equations from data by sparse identification of nonlinear dynamical systems · `2016` · [Reference 15](REFERENCES.md#ref-15) · [Paper](<https://doi.org/10.1073/pnas.1517384113>) · [BibTeX](CITATIONS.md#cite-brunton_discovering_2016)
- **WM-031** Discovering physical laws with parallel symbolic enumeration · `2026` · [Reference 8](REFERENCES.md#ref-8) · [Paper](<https://doi.org/10.1038/s43588-025-00904-8>) · [BibTeX](CITATIONS.md#cite-ruan_discovering_2026)
- **WM-162** Fast and principled equation discovery from chaos to climate · `2026` · [Reference 92](REFERENCES.md#ref-92) · [Paper](<https://doi.org/10.48550/arXiv.2604.11929>) · [BibTeX](CITATIONS.md#cite-zhang_fast_2026)

[All 31 records](data/THEMATIC-INDEX.md#a3-equation-discovery-31)

### Causality and perturbations

- **WM-098** Toward Causal Representation Learning · `2021` · [Reference 16](REFERENCES.md#ref-16) · [Paper](<https://doi.org/10.1109/JPROC.2021.3058954>) · [BibTeX](CITATIONS.md#cite-scholkopf_toward_2021)
- **WM-119** Inferring causation from time series in Earth system sciences · `2019` · [Reference 133](REFERENCES.md#ref-133) · [Paper](<https://doi.org/10.1038/s41467-019-10105-3>) · [BibTeX](CITATIONS.md#cite-runge_inferring_2019)
- **WM-002** Extrapolation Guarantees for Perturbation Modeling Under the Additive Latent Shift Assumption · `2026` · [Reference 5](REFERENCES.md#ref-5) · [Paper](<https://doi.org/10.48550/arXiv.2504.18522>) · [BibTeX](CITATIONS.md#cite-kugelgen_extrapolation_2026)

[All 28 records](data/THEMATIC-INDEX.md#a4-causality-and-perturbations-28)

### Digital twins

- **WM-068** A digital twin for real-time biodiversity forecasting with citizen science data · `2026` · [Reference 11](REFERENCES.md#ref-11) · [Paper](<https://doi.org/10.1038/s41559-025-02966-3>) · [BibTeX](CITATIONS.md#cite-ovaskainen_digital_2026)
- **WM-111** A probabilistic graphical model foundation for enabling predictive digital twins at scale · `2021` · [Reference 96](REFERENCES.md#ref-96) · [Paper](<https://doi.org/10.1038/s43588-021-00069-0>) · [BibTeX](CITATIONS.md#cite-kapteyn_probabilistic_2021)
- **WM-069** A Continual Validation, Updating, and Decision-Making Framework for Self-Adaptive Digital Twins: A Case Study in Additive Manufacturing · `2026` · [Reference 151](REFERENCES.md#ref-151) · [Paper](<https://doi.org/10.48550/arXiv.2607.18164>) · [BibTeX](CITATIONS.md#cite-chen_continual_2026)

[All 17 records](data/THEMATIC-INDEX.md#a5-digital-twins-17)

### Autonomous experimentation

- **WM-085** Real-time experiment-theory closed-loop interaction for autonomous materials science · `2025` · [Reference 66](REFERENCES.md#ref-66) · [Paper](<https://doi.org/10.1126/sciadv.adu7426>) · [BibTeX](CITATIONS.md#cite-liang_real-time_2025)
- **WM-092** An autonomous laboratory for the accelerated synthesis of inorganic materials · `2023` · [Reference 13](REFERENCES.md#ref-13) · [Paper](<https://doi.org/10.1038/s41586-023-06734-w>) · [BibTeX](CITATIONS.md#cite-szymanski_autonomous_2023)
- **WM-102** A mobile robotic chemist · `2020` · [Reference 69](REFERENCES.md#ref-69) · [Paper](<https://doi.org/10.1038/s41586-020-2442-2>) · [BibTeX](CITATIONS.md#cite-burger_mobile_2020)

[All 31 records](data/THEMATIC-INDEX.md#a6-autonomous-experimentation-31)

### Molecular and biological design

- **WM-100** Scaling deep learning for materials discovery · `2023` · [Reference 9](REFERENCES.md#ref-9) · [Paper](<https://doi.org/10.1038/s41586-023-06735-9>) · [BibTeX](CITATIONS.md#cite-merchant_scaling_2023)
- **WM-101** Highly accurate protein structure prediction with AlphaFold · `2021` · [Reference 33](REFERENCES.md#ref-33) · [Paper](<https://doi.org/10.1038/s41586-021-03819-2>) · [BibTeX](CITATIONS.md#cite-jumper_highly_2021)
- **WM-121** Clustering predicted structures at the scale of the known protein universe · `2023` · [Reference 182](REFERENCES.md#ref-182) · [Paper](<https://doi.org/10.1038/s41586-023-06510-w>) · [BibTeX](CITATIONS.md#cite-barrio-hernandez_clustering_2023)

[All 21 records](data/THEMATIC-INDEX.md#a7-molecular-and-biological-design-21)

### Scientific agents

- **WM-021** ATLAS: Active Theory Learning for Automated Science · `2026` · [Reference 12](REFERENCES.md#ref-12) · [Paper](<https://doi.org/10.48550/arXiv.2606.12386>) · [BibTeX](CITATIONS.md#cite-elteto_atlas_2026)
- **WM-086** The Automation of Science · `2009` · [Reference 194](REFERENCES.md#ref-194) · [Paper](<https://doi.org/10.1126/science.1165620>) · [BibTeX](CITATIONS.md#cite-king_automation_2009)
- **WM-112** Mathematical discoveries from program search with large language models · `2024` · [Reference 29](REFERENCES.md#ref-29) · [Paper](<https://doi.org/10.1038/s41586-023-06924-6>) · [BibTeX](CITATIONS.md#cite-romera-paredes_mathematical_2024)

[All 15 records](data/THEMATIC-INDEX.md#a8-scientific-agents-15)

## Comparative case studies

| Case | What the source supports | Scope of the evidence |
| --- | --- | --- |
| [PSE · WM-031](REFERENCES.md#ref-8) | Symbolic equation recovery within a defined expression grammar | Retrospective benchmarks delimit the recovered equations and evaluated conditions |
| [ATLAS · WM-021](REFERENCES.md#ref-12) | Active hypothesis discrimination and ensemble revision | Validation uses simulated agents and known ground truth |
| [A-Lab · WM-092](REFERENCES.md#ref-13) | Adaptive synthesis and phase confirmation under physical feedback | Product-level novelty and separation of selection and confirmation remain open |
| [Biodiversity twin · WM-068](REFERENCES.md#ref-11) | Continuous monitoring and updated species-distribution predictions | Held-out tests support predictive claims within the monitored setting |

[![Evidence pathways across the four comparative cases](figures/05-case-evidence-pathways.png)](figures/05-case-evidence-pathways.png)

## Data and evaluation

| Resource | Coverage and use |
| --- | --- |
| [Archived literature ledger](data/README.md#archived-corpus-baseline) | 177 records and 1,062 record–gate entries. Use the [sensitivity tables](data/composition-sensitivity.csv) to inspect the effect of the four nested corpus subsets. |
| [Source-anchored packets](benchmark/atlas-corpus-177/README.md) | One claim-level question per study. Use the WM study ID to join the frozen packet IDs to the current [manuscript reference numbers](data/references.csv). |
| [Controlled diagnostic data](benchmark/discovery-data/README.md) | Seed-based synthetic splits for D1 and D2, plus a chronological holdout on measured EMPS data for D3. |
| [Bibliography](REFERENCES.md) | 199 manuscript references, including 177 corpus records and 22 background references. |

The archived ledger records the original broad gate judgments. The packet audit applies named criteria to supplied excerpts. The distinction matters when comparing the counts shown in Figure 6.

## Sci-Bench

| Track | Evaluation unit | Reported results |
| --- | --- | --- |
| 1 · [Source-Anchored Evidence](benchmark/atlas-corpus-177/README.md) | 177 questions, 855 page-located excerpts, and 2,529 judgments across 17 criteria | 99 packets support the candidate definition. One supports all six discovery requirements (AMASE, WM-085). [Reported summary](benchmark/atlas-corpus-177/reported/atlas-summary.json) |
| 2 · [Controlled Diagnostic](benchmark/discovery-data/README.md) | D1 mechanism recovery, D2 separated validation, and D3 holdout prediction from 10,001 EMPS measurements | [D1 and D2 simulation results](benchmark/discovery-data/generated/simulation-results.json) · [D3 EMPS results](benchmark/discovery-data/generated/emps-results.json) |

[![Sci-Bench packet-grounded audit](figures/06-scibench-audit.png)](figures/06-scibench-audit.png)

The [Sci-Bench guide](benchmark/Sci-Bench.md#reproduce-the-reported-analyses) provides local commands to rebuild the Track 1 report from saved responses, rerun the Track 2 diagnostics, and recompute the archived baseline.

## Citation

Cite the December 2026 manuscript when using the framework, corpus, or benchmark. The full contributor list appears in the manuscript’s Contributions section and in the [GitHub citation metadata](CITATION.cff).

```bibtex
@misc{wei2026sciwmeval,
  title  = {{SciWM-Eval}: Qualifying World Models for Scientific Discovery},
  author = {Wei, Jingxuan and
            Zhu, Junnan and
            Tian, Lixu and
            Wu, Xiaoming and
            Yu, Bihui and
            Gu, Shujun and
            Sun, Yifei and
            Qin, Xiaotian and
            Wang, Jiaxing and
            Tan, Song and
            Fu, Jiahao and
            Liu, Yuwen and
            Liang, Daojun and
            Tang, Cheng and
            Li, Siyuan and
            Dong, Jie and
            Xu, Yuhang and
            Liao, Yanghaoyu and
            Ji, Ruolin and
            Kong, Hanlin and
            Guo, Zheng and
            Liu, Xiaohan and
            Guo, Yang},
  year   = {2026},
  month  = dec,
  url    = {https://github.com/L1ngxY/SciWM-Eval}
}
```

## Contributing

For a citation, corpus entry, or benchmark correction, please [open an issue](https://github.com/L1ngxY/SciWM-Eval/issues) or [submit a pull request](https://github.com/L1ngxY/SciWM-Eval/pulls). Include the WM study ID or task ID, the paper or file link, and the page, figure, table, or metric that supports the change.

Repository organization draws on [EduWM](https://github.com/wxx827/EduWM).

