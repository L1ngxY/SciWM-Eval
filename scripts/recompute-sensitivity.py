"""Reproduce the SciWM-Eval analysis of the archived claim labels."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
GATES = {
    "forward": "前向预测",
    "intervention": "干预效应",
    "mechanism": "机制主张",
    "digital_twin": "数字孪生",
    "discovery_utility": "发现效用",
    "prospective_discovery": "前瞻发现",
}
CORPUS_GATES = tuple(gate for gate in GATES if gate != "digital_twin")
OUTCOMES = ("yes", "no", "not_applicable")
INPUTS = (
    "corpus-index.csv",
    "evidence-matrix.csv",
    "claim-gate-audit.csv",
    "claim-gate-summary.csv",
)


def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def by_study(rows):
    indexed = {row["study_id"]: row for row in rows}
    expected = {f"WM-{number:03d}" for number in range(1, 178)}
    require(len(rows) == len(expected) and indexed.keys() == expected,
            "Expected one record for every ID WM-001 through WM-177.")
    return indexed


def audit_gates(index, rows, archived_summary):
    expected = {(study, f"claim_gate_{gate}") for study in index for gate in GATES}
    actual = {(row["study_id"], row["claim_gate"]) for row in rows}
    require(actual == expected and len(rows) == len(expected),
            "The ledger must contain each of the six gates once per study.")
    archived_by_name = {row["claim_gate"]: row for row in archived_summary}
    require(len(archived_summary) == len(GATES)
            and archived_by_name.keys() == set(GATES.values()),
            "The archived summary must contain one row per named gate.")
    counts = {f"claim_gate_{gate}": Counter() for gate in GATES}
    for row in rows:
        study, gate, value = row["study_id"], row["claim_gate"], row["gate_value"]
        require(value in OUTCOMES and index[study][gate] == value,
                f"Invalid or mismatched ledger value for {study} / {gate}.")
        counts[gate][value] += 1

    results = {}
    for gate, archived_name in GATES.items():
        yes, no, not_applicable = (counts[f"claim_gate_{gate}"][value] for value in OUTCOMES)
        archived = archived_by_name[archived_name]
        require((yes, no, not_applicable, len(index)) == tuple(
            int(archived[column]) for column in ("yes", "no", "not_applicable", "audited_n")
        ), f"Archived totals differ for {gate}.")
        results[gate] = {
            "yes": yes,
            "no": no,
            "not_applicable": not_applicable,
            "applicable_n": yes + no,
            "positive_percent": round(100 * yes / (yes + no), 6),
        }
    return results


def analyze_subsets(index, matrix):
    conceptual = {study for study, row in matrix.items()
                  if row["evidence_source_class"] == "conceptual_review"}
    evaluation_methods = {"WM-040", "WM-048"}
    disputed_cases = {"WM-021", "WM-031", "WM-092"}
    subsets = (
        ("Broad archive", set()),
        ("Exclude conceptual/review", conceptual),
        ("Also exclude evaluation methods", conceptual | evaluation_methods),
        ("Also exclude three disputed cases", conceptual | evaluation_methods | disputed_cases),
    )
    results = []
    for label, excluded in subsets:
        records = [row for study, row in index.items() if study not in excluded]
        n = len(records)
        result = {"subset": label, "n": n, "excluded_ids": ";".join(sorted(excluded))}
        for gate in CORPUS_GATES:
            positives = sum(row[f"claim_gate_{gate}"] == "yes" for row in records)
            result[gate] = positives
            result[f"{gate}_percent"] = round(100 * positives / n, 6)
        results.append(result)
    expected = (
        (177, 149, 117, 27, 107, 9),
        (160, 149, 116, 27, 90, 9),
        (158, 149, 114, 27, 90, 9),
        (155, 146, 112, 27, 89, 9),
    )
    actual = tuple(tuple(row[key] for key in ("n", *CORPUS_GATES)) for row in results)
    require(actual == expected, "Composition sensitivity differs from the manuscript.")
    return results


def loop_counts(index):
    physical = {study for study, row in index.items() if row["physical_closed_loop_flag"] == "√"}
    experiment = {study for study, row in index.items() if row["prospective_experiment_flag"] == "√"}
    discovery = {study for study, row in index.items()
                 if row["claim_gate_prospective_discovery"] == "yes"}
    counts = {
        "prospective_experiment": len(experiment),
        "physical_loop": len(physical),
        "prospective_discovery": len(discovery),
        "both": len(physical & discovery),
        "physical_only": len(physical - discovery),
        "discovery_only": len(discovery - physical),
        "neither": len(index.keys() - (physical | discovery)),
        "neither_among_prospective_experiments": len(experiment - (physical | discovery)),
    }
    require(physical | discovery <= experiment and tuple(counts.values()) == (51, 29, 9, 0, 29, 9, 139, 13),
            "Loop or discovery counts differ from the manuscript.")
    return counts


def analyze():
    index = by_study(read_csv("corpus-index.csv"))
    matrix = by_study(read_csv("evidence-matrix.csv"))
    gates = audit_gates(index, read_csv("claim-gate-audit.csv"), read_csv("claim-gate-summary.csv"))
    subsets = analyze_subsets(index, matrix)
    patterns = Counter(
        "+".join(gate for gate in CORPUS_GATES if row[f"claim_gate_{gate}"] == "yes") or "none"
        for row in index.values()
    )
    replication = Counter(row["independent_replication"] for row in index.values())
    evidence_levels = Counter(row["evidence_level"] for row in index.values())
    require(replication == {"not_verified": 162, "not_reported": 15} and evidence_levels["E5"] == 0,
            "Replication or E5 counts differ from the manuscript.")
    return {
        "corpus_freeze_date": "2026-09-19",
        "manuscript_date": "2026-12-07",
        "input_sha256": {name: hashlib.sha256((DATA / name).read_bytes()).hexdigest() for name in INPUTS},
        "records": len(index),
        "record_gate_pairs": len(index) * len(GATES),
        "gate_totals": gates,
        "subsets": subsets,
        "exact_patterns": [{"pattern": pattern, "n": n} for pattern, n in patterns.most_common()],
        "loop_discovery_intersection": loop_counts(index),
        "independent_replication": dict(replication),
        "e5": evidence_levels["E5"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="Write regenerated CSV and JSON here.")
    args = parser.parse_args()
    try:
        result = analyze()
    except ValueError as error:
        parser.exit(1, f"Validation failed: {error}\n")
    report = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output_dir is None:
        print(report, end="")
        return

    args.output_dir.mkdir(parents=True, exist_ok=True)
    subsets = result["subsets"]
    with (args.output_dir / "composition-sensitivity.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(subsets[0]))
        writer.writeheader()
        writer.writerows(subsets)
    (args.output_dir / "sensitivity-analysis.json").write_text(report, encoding="utf-8")
    print(f"Validated {result['records']} records and {result['record_gate_pairs']} gate entries.")


if __name__ == "__main__":
    main()
