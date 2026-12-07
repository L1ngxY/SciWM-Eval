"""Build source-anchored development items and run controlled discovery experiments."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "benchmark" / "discovery-data"
VERDICTS = ("supported", "insufficient", "contradicted")
EFFECTS = (-0.8, -0.35, 0.35, 0.8)
ACTIONS = (-1.0, -0.5, 0.0, 0.5, 1.0)
SIGMA = 0.45
QUERY_BUDGET = 8
WORLDS = 600
CANDIDATE_COUNTS = (8, 32, 128)
SCREEN_REPEATS = 3
VALIDATION_REPEATS = SCREEN_REPEATS
UTILITY_THRESHOLD = 0.5
EMPS_BLOB = "7055d8de53ae193c9860c69f3e5630a51f0a54f2"


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_compressed_jsonl(path, rows):
    with path.open("wb") as destination:
        with gzip.GzipFile(fileobj=destination, mode="wb", mtime=0) as compressed:
            for row in rows:
                compressed.write((json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8"))


def read_jsonl(path):
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def export_real_data(output):
    studies = json.loads((DATA / "real-development.json").read_text(encoding="utf-8"))
    items, reference, evidence = [], [], []
    development_ids = {study["study_id"] for study in studies}
    for study in studies:
        for evidence_id, fragment in study["evidence"].items():
            evidence.append({
                **fragment, "id": evidence_id, "study_id": study["study_id"],
                "source": study["sources"][fragment["source"]],
            })
        for item in study["items"]:
            assert all(set(group) <= study["evidence"].keys()
                       for group in item["acceptable_evidence"])
            public_fields = ("id", "pair_id", "origin", "claim")
            items.append({
                **{field: item[field] for field in public_fields},
                "study_id": study["study_id"], "system_family": study["system_family"],
                "evidence_ids": list(study["evidence"]), "split": "development",
            })
            reference.append({
                **{key: item[key] for key in ("id", "pair_id", "verdict", "condition",
                                             "acceptable_evidence")},
                "status": "draft_single_pass",
            })
    with (ROOT / "data" / "corpus-index.csv").open(encoding="utf-8-sig", newline="") as handle:
        queue = [
            {**{key: row[key] for key in ("study_id", "title", "doi", "arxiv_id", "source_url")},
             "split": "development" if row["study_id"] in development_ids else "unassigned"}
            for row in csv.DictReader(handle)
        ]
    for name, rows in (("real-development", items), ("real-development-reference", reference),
                       ("real-evidence", evidence), ("source-queue", queue)):
        write_jsonl(output / f"{name}.jsonl", rows)
    return {"development_studies": len(studies), "development_claims": len(items),
            "evidence_fragments": len(evidence), "source_queue": len(queue)}


def partition(seed):
    remainder = seed % 10
    return "train" if remainder < 6 else "development" if remainder < 8 else "test"


def mechanism_experiment(seed):
    rng = Random(10000 + seed)
    truth = rng.choice(EFFECTS)
    drift = rng.uniform(0.4, 2.0)
    regime = rng.choice(("linear", "saturating"))

    def feature(action):
        return action if regime == "linear" else math.tanh(1.5 * action)

    # At action zero all mechanisms make the same observation-only prediction.
    observational = []
    for _ in range(24):
        state = rng.uniform(-1, 1)
        observational.append([state, drift * state + rng.gauss(0, SIGMA)])
    drift_estimate = sum(state * outcome for state, outcome in observational)
    drift_estimate /= sum(state**2 for state, _ in observational)
    query_context = [rng.uniform(-1, 1) for _ in range(QUERY_BUDGET)]
    query_noise = [rng.gauss(0, SIGMA) for _ in range(QUERY_BUDGET)]
    random_schedule = rng.choices(ACTIONS, k=QUERY_BUDGET)
    validation = []
    for action in (-0.75, 0.0, 0.75):
        for _ in range(12):
            state = rng.uniform(-1, 1)
            validation.append([state, action, drift * state + truth * feature(action)
                               + rng.gauss(0, SIGMA)])

    trials = []
    for selection_policy in ("random", "disagreement"):
        for feedback in ("frozen", "updated"):
            weights = [1 / len(EFFECTS)] * len(EFFECTS)
            observations = []
            for step, (state, noise) in enumerate(zip(query_context, query_noise)):
                if selection_policy == "disagreement":
                    # For this candidate family, weighted predictive variance is
                    # proportional to feature(action) squared.
                    action = max(ACTIONS, key=lambda value: abs(feature(value)))
                    if step % 2:
                        action = -action
                else:
                    action = random_schedule[step]
                outcome = drift * state + truth * feature(action) + noise
                if feedback == "updated":
                    for index, effect in enumerate(EFFECTS):
                        residual = outcome - drift_estimate * state - effect * feature(action)
                        weights[index] *= math.exp(-0.5 * (residual / SIGMA) ** 2)
                    total = sum(weights)
                    weights = [weight / total for weight in weights]
                observations.append({"state": state, "action": action, "outcome": outcome,
                                     "candidate_weights": weights.copy()})
            best_weight = max(weights)
            winners = [effect for effect, weight in zip(EFFECTS, weights)
                       if math.isclose(weight, best_weight, rel_tol=1e-12)]
            prediction = winners[0] if len(winners) == 1 else None
            expected = sum(effect * weight for effect, weight in zip(EFFECTS, weights))

            def rmse(test_rows):
                return math.sqrt(mean((outcome - drift_estimate * state
                                       - expected * feature(action)) ** 2
                                      for state, action, outcome in test_rows))

            trials.append({
                "policy": selection_policy, "feedback": feedback, "observations": observations,
                "prediction": prediction, "recovered": prediction == truth,
                "observational_rmse": rmse(row for row in validation if row[1] == 0),
                "intervention_rmse": rmse(row for row in validation if row[1] != 0),
            })
    return {"id": f"M-{seed:04}", "split": partition(seed), "regime": regime,
            "observational_rows": observational, "final_test_rows": validation, "trials": trials,
            "true_effect": truth}


def selection_experiment(seed):
    rng = Random(20000 + seed)
    candidates = []
    for index in range(max(CANDIDATE_COUNTS)):
        truth = rng.gauss(0.36, 0.12)
        screening = [rng.gauss(truth, 0.22) for _ in range(SCREEN_REPEATS)]
        validation = [rng.gauss(truth, 0.22) for _ in range(VALIDATION_REPEATS)]
        candidates.append({"id": index, "true_utility": truth,
                           "screening": screening, "validation": validation})
    outcomes = []
    for count in CANDIDATE_COUNTS:
        selected = max(candidates[:count], key=lambda row: mean(row["screening"]))
        in_sample = mean(selected["screening"])
        held_out = mean(selected["validation"])
        is_negative = selected["true_utility"] < UTILITY_THRESHOLD
        outcomes.append({
            "candidate_count": count, "selected_id": selected["id"],
            "screening_mean": in_sample, "validation_mean": held_out,
            "optimism": in_sample - held_out, "selected_below_threshold": is_negative,
            "screening_false_accept": is_negative and in_sample >= UTILITY_THRESHOLD,
            "validation_false_accept": is_negative and held_out >= UTILITY_THRESHOLD,
        })
    return {"id": f"V-{seed:04}", "split": partition(seed), "candidates": candidates,
            "outcomes": outcomes}


def run_emps(output):
    import numpy as np

    raw_data = (DATA / "emps-source.csv").read_bytes()
    # Git blob identity as reported by the upstream repository's file API.
    raw_data = raw_data.replace(b"\r\n", b"\n")
    header = f"blob {len(raw_data)}\0".encode("ascii")
    if hashlib.sha1(header + raw_data).hexdigest() != EMPS_BLOB:
        raise ValueError("EMPS source differs from the recorded upstream Git blob.")
    measurements = np.loadtxt(raw_data.decode("ascii").splitlines(), delimiter=",")
    if measurements.shape != (10001, 4) or not np.isfinite(measurements).all():
        raise ValueError("Unexpected EMPS shape or invalid measurement.")
    position, velocity, acceleration, force = measurements.T
    midpoint = len(measurements) // 2
    columns = {"bias": np.ones(len(measurements)), "position": position,
               "velocity": velocity, "force": force, "velocity_sign": np.sign(velocity)}
    candidates = {
        "mean": ("bias",),
        "linear": ("bias", "position", "velocity", "force"),
        "linear_plus_coulomb": ("bias", "position", "velocity", "force", "velocity_sign"),
    }
    results = {}
    estimates = {}
    for model, names in candidates.items():
        design = np.column_stack([columns[name] for name in names])
        weights = np.linalg.lstsq(design[:midpoint], acceleration[:midpoint], rcond=None)[0]
        estimates[model] = design @ weights
        residuals = acceleration - estimates[model]
        results[model] = {
            "coefficients": dict(zip(names, weights.tolist())),
            "train_rmse": float(np.sqrt(np.mean(residuals[:midpoint] ** 2))),
            "test_rmse": float(np.sqrt(np.mean(residuals[midpoint:] ** 2))),
        }
    with (output / "emps-holdout-predictions.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["source_row_zero_based", "measured_acceleration", *candidates])
        for index in range(midpoint, len(measurements)):
            writer.writerow([index, acceleration[index], *[estimates[name][index] for name in candidates]])
    write_json(output / "emps-results.json", {
        "source": "https://github.com/intell-sci-comput/PSE/blob/main/data/emps/emps.csv",
        "source_git_blob": EMPS_BLOB,
        "split": {"train_rows": midpoint, "test_rows": len(measurements) - midpoint},
        "target": "acceleration supplied in the PSE preprocessed dataset",
        "test_scope": "chronological holdout in one supplied record",
        "results": results,
    })
    return {"source_git_blob": EMPS_BLOB, "measurement_rows": len(measurements)}


def summarize(mechanisms, selections):
    mechanism_groups, selection_groups = defaultdict(list), defaultdict(list)
    for world in mechanisms:
        if world["split"] == "test":
            for trial in world["trials"]:
                mechanism_groups[f'{trial["policy"]}/{trial["feedback"]}'].append(trial)
    for world in selections:
        if world["split"] == "test":
            for result in world["outcomes"]:
                selection_groups[str(result["candidate_count"])].append(result)
    mechanism_metrics = ("recovered", "observational_rmse", "intervention_rmse")
    selection_metrics = ("optimism", "selected_below_threshold",
                         "screening_false_accept", "validation_false_accept")
    comparisons = {}
    for first, second in (("disagreement/updated", "random/updated"),
                          ("disagreement/updated", "disagreement/frozen"),
                          ("random/updated", "random/frozen")):
        comparisons[f"{first} - {second}"] = {
            metric: paired_difference(mechanism_groups[first], mechanism_groups[second], metric)
            for metric in mechanism_metrics
        }
    return {
        "mechanism": {key: {"n": len(rows), **{
            field: mean(row[field] for row in rows) for field in mechanism_metrics},
            "abstention": mean(row["prediction"] is None for row in rows)}
            for key, rows in mechanism_groups.items()},
        "mechanism_paired": comparisons,
        "selection": {key: {"n": len(rows), **{
            field: mean(row[field] for row in rows) for field in selection_metrics},
            "screening_minus_validation_false_accept": paired_difference(
                rows, rows, "screening_false_accept", "validation_false_accept"),
            "screening_minus_validation_mean": paired_difference(
                rows, rows, "screening_mean", "validation_mean")}
            for key, rows in selection_groups.items()},
    }


def paired_difference(first, second, first_metric, second_metric=None):
    differences = [left[first_metric] - right[second_metric or first_metric]
                   for left, right in zip(first, second, strict=True)]
    rng = Random(73483)
    resamples = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(2000))
    return {"mean": mean(differences), "bootstrap_95": [resamples[50], resamples[1949]]}


def score(reference_path, prediction_path):
    reference_rows = read_jsonl(reference_path)
    prediction_rows = read_jsonl(prediction_path)
    reference = {row["id"]: row for row in reference_rows}
    predictions = {row["id"]: row for row in prediction_rows}
    if (not reference or reference.keys() != predictions.keys()
            or len(reference) != len(reference_rows) or len(predictions) != len(prediction_rows)):
        raise ValueError("Expected exactly one prediction per unique reference item.")
    counts = defaultdict(Counter)
    pair_correct = defaultdict(list)
    complete, recall, precision, unsupported, false_accepted = [], [], [], 0, 0
    for item_id, gold in reference.items():
        prediction = predictions[item_id]
        expected, actual = gold["verdict"], prediction["verdict"]
        if actual not in VERDICTS or not isinstance(prediction["evidence_ids"], list):
            raise ValueError(f"Invalid verdict or evidence list for {item_id}.")
        counts[expected][actual] += 1
        pair_correct[gold["pair_id"]].append(actual == expected)
        evidence_ids = set(prediction["evidence_ids"])
        alternatives = [set(group) for group in gold["acceptable_evidence"]]
        recall.append(max(len(group & evidence_ids) / len(group) for group in alternatives))
        precision.append(max(len(group & evidence_ids) / len(evidence_ids)
                             for group in alternatives) if evidence_ids else 0.0)
        complete.append(actual == expected and any(group <= evidence_ids for group in alternatives))
        unsupported += expected != "supported"
        false_accepted += expected != "supported" and actual == "supported"
    f1 = {}
    for label in VERDICTS:
        true_positive = counts[label][label]
        denominator = sum(counts[label].values()) + sum(row[label] for row in counts.values())
        if denominator:
            f1[label] = 2 * true_positive / denominator
    return {"n": len(reference), "macro_f1": mean(f1.values()), "f1_by_verdict": f1,
            "evidence_recall": mean(recall), "evidence_precision": mean(precision),
            "verdict_and_complete_evidence": mean(complete),
            "pair_accuracy": mean(all(pair) for pair in pair_correct.values()),
            "unsupported_acceptance": false_accepted / unsupported if unsupported else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--output-dir", type=Path)
    action.add_argument("--score", nargs=2, type=Path, metavar=("REFERENCE", "PREDICTIONS"))
    args = parser.parse_args()
    if args.score:
        print(json.dumps(score(*args.score), indent=2))
        return
    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    real_counts = export_real_data(output)
    mechanisms = [mechanism_experiment(seed) for seed in range(WORLDS)]
    selections = [selection_experiment(seed) for seed in range(WORLDS)]
    write_compressed_jsonl(output / "simulated-mechanisms.jsonl.gz", mechanisms)
    write_compressed_jsonl(output / "simulated-selection.jsonl.gz", selections)
    write_json(output / "simulation-results.json", summarize(mechanisms, selections))
    write_json(output / "manifest.json", {
        "real_data": real_counts, "real_test_status": "requires_independent_adjudication",
        "emps": run_emps(output),
        "simulation_splits_per_experiment": dict(Counter(row["split"] for row in mechanisms)),
        "mechanism": {"seed_base": 10000, "effects": EFFECTS, "actions": ACTIONS,
                      "observation_noise_sd": SIGMA, "query_budget": QUERY_BUDGET},
        "selection": {"seed_base": 20000, "candidate_counts": CANDIDATE_COUNTS,
                      "screening_repeats": SCREEN_REPEATS, "validation_repeats": VALIDATION_REPEATS,
                      "utility_threshold": UTILITY_THRESHOLD},
    })


if __name__ == "__main__":
    main()
