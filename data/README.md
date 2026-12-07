# Corpus and data

The archive comprises 177 publication-level records frozen on **2026-09-19**. The **2026-12-07** paper uses the archived evidence coding and a December bibliographic revision. Join record-level tables on `study_id` and use `citation_key` or `reference_number` to connect records to the paper bibliography.

| File | Contents |
| --- | --- |
| [corpus-index.csv](corpus-index.csv) | One row per record with capability, evidence, loop flags, and all six gate labels |
| [claim-gate-audit.csv](claim-gate-audit.csv) | One row per record and claim family, with archived rationale and adjudication source |
| [evidence-matrix.csv](evidence-matrix.csv) | Full coded evidence fields, including original Chinese annotations |
| [claim-gate-summary.csv](claim-gate-summary.csv) · [corpus-summary.csv](corpus-summary.csv) | Archived totals and corpus descriptors |
| [composition-sensitivity.csv](composition-sensitivity.csv) · [sensitivity-analysis.json](sensitivity-analysis.json) | Recomputed sensitivity, gate results, joint patterns, and loop intersections |
| [THEMATIC-INDEX.md](THEMATIC-INDEX.md) · [thematic-index.csv](thematic-index.csv) | Appendix A themes joined to the stable study IDs and reference numbers |
| [bibliographic-audit.csv](bibliographic-audit.csv) · [corpus-bibliography-map.csv](corpus-bibliography-map.csv) | Revised bibliographic metadata and its mapping to the manuscript bibliography |
| [citation-source-reconciliation.csv](citation-source-reconciliation.csv) | Revised references and the corresponding archived evidence source |
| [references.csv](references.csv) · [references.bib](references.bib) | The manuscript's 199 references, with 177 assigned corpus IDs |
| [provenance.json](provenance.json) | Source and repository hashes for archived tables |

## Archived corpus baseline

| Claim family | Positive archived labels | Share |
| --- | ---: | ---: |
| Forward modeling | 149 / 177 | 84.2% |
| Intervention modeling | 117 / 177 | 66.1% |
| Mechanism modeling | 27 / 177 | 15.3% |
| Digital-twin status | 12 / 20 applicable | 60.0% |
| Discovery utility | 107 / 177 | 60.5% |
| Prospective discovery | 9 / 177 | 5.1% |

Claim families overlap. Counts reflect historical labels in this corpus. The four source-level interpretations retain their original archived labels for these calculations. The [sensitivity results](composition-sensitivity.csv) report the nested subsets of 177, 160, 158, and 155 records.

## Reading the archive

The gate export uses `yes`, `no`, and `not_applicable`. A `no` covers contrary, missing, or insufficient evidence. The digital-twin gate uses the 20 applicable records as its denominator. Historical local-fulltext flags record what the archive indexed. Later source checks found source identity mismatches for WM-052, WM-053, WM-054, WM-063, WM-068, WM-092, and WM-094. The paper's Section 6 reports updated source interpretations for the comparative cases. Recomputing archived totals verifies arithmetic consistency. Reassessing qualification rates requires verifying source identity, recoding conditions individually, and obtaining independent ratings from multiple assessors.

The evidence matrix replaces 12 local PDF paths in the reproducibility field with a marker. The bibliographic revision updates one source URL in the matrix and preserves the archived coding and gate labels. The bibliography retains the 199 manuscript citation keys and citation fields and omits embedded abstracts, reference-manager paths, and ancillary catalog fields. The reference numbers follow the 2026-12-07 paper. Join the frozen [Track 1 packets](../benchmark/atlas-corpus-177/README.md) on the WM study ID. Source hashes record the pre-export identity of the evidence tables.

Run `python scripts/recompute-sensitivity.py` from the repository root to verify record–gate consistency and report the totals. Add `--output-dir results` to write CSV and JSON. The archived source-class label `conceptual_review` and 2026-11-01 sensitivity baseline are historical metadata. For source-level qualification, use the [evaluation protocol](../benchmark/SciWM-Eval.md).

