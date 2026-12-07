"""Run the text Atlas corpus on a local vLLM GPU checkpoint."""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import tempfile
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    "atlas_pilot", Path(__file__).with_name("run-paper-evidence-pilot.py")
)
atlas = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(atlas)


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_inputs(data, smoke):
    items = atlas.index(atlas.read_jsonl(data / "items.jsonl"))
    requests = atlas.index(atlas.read_jsonl(data / "requests.jsonl"))
    if not items or items.keys() != requests.keys():
        raise ValueError("Item IDs and request IDs differ.")
    schema = json.loads((data / "response-schema.json").read_text(encoding="utf-8"))
    selected = []
    for entry in items.values():
        if smoke and entry.get("question_origin") != "pilot_claim":
            continue
        messages = []
        for message in requests[entry["id"]]["messages"]:
            parts = message["content"]
            if any(part["type"] != "text" for part in parts):
                raise ValueError(f'The text-only runner cannot process images in {entry["id"]}.')
            messages.append({"role": message["role"],
                             "content": "\n\n".join(part["text"] for part in parts)})
        selected.append((entry, messages))
    if not selected:
        raise ValueError("No questions selected.")
    return selected, schema


def item_schema(schema, item):
    query_schema = copy.deepcopy(schema)
    checks = query_schema["properties"]["checks"]
    count = len(item["checks"])
    checks.update(minItems=count, maxItems=count)
    keys = checks["items"]["properties"]
    keys["id"]["enum"] = [check["id"] for check in item["checks"]]
    keys["evidence_ids"]["items"]["enum"] = item["evidence_ids"]
    return query_schema


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=path.name, suffix=".tmp", delete=False
    ) as handle:
        handle.write(json.dumps(value, ensure_ascii=False) + "\n")
    os.replace(handle.name, path)


def validate_checks(item, raw):
    checks = atlas.parse_reply(raw, {check["id"] for check in item["checks"]},
                               set(item["evidence_ids"]))
    for check in checks:
        if not check["reason"].strip():
            raise ValueError(f'Check {check["id"]} has no reason.')
        if check["status"] != "insufficient" and not check["evidence_ids"]:
            raise ValueError(f'Check {check["id"]} needs a cited evidence ID.')
    return checks


def run(args, selected, schema):
    model = args.model.resolve(strict=True)
    if not (model / "config.json").is_file():
        raise ValueError("Pass a local checkpoint directory containing config.json.")
    if not any(model.glob("*.safetensors")) and not any(model.glob("pytorch_model*.bin")):
        raise ValueError("The checkpoint directory does not contain model weights.")
    from vllm import LLM, SamplingParams, __version__ as vllm_version
    from vllm.sampling_params import StructuredOutputsParams

    output = args.output
    completed_dir, errors_dir = output / "per-item", output / "errors"
    completed_dir.mkdir(parents=True, exist_ok=True)
    errors_dir.mkdir(exist_ok=True)
    metadata_path = output / "run-config.json"
    config = {
        "model": str(model),
        "model_config_sha256": sha256(model / "config.json"),
        "vllm": vllm_version,
        "inputs": {name: sha256(args.data / name) for name in
                   ("items.jsonl", "requests.jsonl", "response-schema.json", "rubric.json")},
        "smoke": args.smoke, "context": args.max_model_len,
        "max_new_tokens": args.max_new_tokens, "dtype": "bfloat16", "seed": args.seed,
        "temperature": 0, "enable_thinking": False,
    }
    if metadata_path.exists():
        if json.loads(metadata_path.read_text(encoding="utf-8")) != config:
            raise ValueError("Run configuration changed. Choose a new output directory.")
    else:
        atomic_json(metadata_path, config)

    completed = {}
    for item, _ in selected:
        path = completed_dir / f'{item["id"]}.json'
        if path.is_file():
            answer = json.loads(path.read_text(encoding="utf-8"))
            if answer["id"] != item["id"]:
                raise ValueError(f"Saved response has the wrong item ID: {path}")
            validate_checks(item, json.dumps({"checks": answer["checks"]}))
            completed[item["id"]] = answer
    pending = [(i, messages) for i, messages in selected if i["id"] not in completed]
    print(f"Selected {len(selected)}, already saved {len(completed)}, pending {len(pending)}.", flush=True)
    if pending:
        llm = LLM(model=str(model), dtype="bfloat16", tensor_parallel_size=1,
                  max_model_len=args.max_model_len, max_num_seqs=args.batch_size,
                  gpu_memory_utilization=args.gpu_memory_utilization,
                  generation_config="vllm", seed=args.seed)
        for start in range(0, len(pending), args.batch_size):
            batch = pending[start:start + args.batch_size]
            params = [SamplingParams(
                temperature=0.0, max_tokens=args.max_new_tokens, seed=args.seed,
                structured_outputs=StructuredOutputsParams(json=item_schema(schema, item)),
            ) for item, _ in batch]
            results = llm.chat([messages for _, messages in batch], sampling_params=params,
                               chat_template_kwargs={"enable_thinking": False}, use_tqdm=False)
            for (item, _), result in zip(batch, results, strict=True):
                item_id = item["id"]
                completion = result.outputs[0]
                try:
                    checks = validate_checks(item, completion.text)
                except (ValueError, KeyError, TypeError) as error:
                    atomic_json(errors_dir / f"{item_id}.json",
                                {"id": item_id, "error": str(error), "raw": completion.text,
                                 "finish_reason": completion.finish_reason})
                    print(f"Invalid response: {item_id}. See errors/.", flush=True)
                    continue
                answer = {"id": item_id, "checks": checks, "backend": "vllm",
                          "model": model.name, "visible_evidence": item["evidence_ids"]}
                atomic_json(completed_dir / f"{item_id}.json", answer)
                completed[item_id] = answer
                (errors_dir / f"{item_id}.json").unlink(missing_ok=True)
                print(f"Saved {item_id} ({len(completed)}/{len(selected)}).", flush=True)
    response_path = output / "responses.jsonl"
    atlas.write_jsonl(response_path, [completed[i["id"]] for i, _ in selected
                                     if i["id"] in completed])
    if len(completed) != len(selected):
        raise SystemExit(f"{len(completed)}/{len(selected)} valid responses. Check errors/ and resubmit to resume.")
    if args.smoke:
        with tempfile.TemporaryDirectory() as temp:
            subset = Path(temp)
            atlas.write_jsonl(subset / "items.jsonl", [i for i, _ in selected])
            (subset / "rubric.json").write_bytes((args.data / "rubric.json").read_bytes())
            atlas.report_atlas(subset, response_path, output)
    else:
        atlas.report_atlas(args.data, response_path, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--model", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--smoke", action="store_true", help="Use the three reviewed pilot questions.")
    parser.add_argument("--validate-only", action="store_true", help="Check inputs without loading a model.")
    parser.add_argument("--max-model-len", type=int, default=8192)
    parser.add_argument("--max-new-tokens", type=int, default=2000)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.85)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if not args.validate_only and (args.model is None or args.output is None):
        parser.error("--model and --output are required for inference.")
    if args.batch_size < 1 or not 0 < args.max_new_tokens < args.max_model_len:
        parser.error("Use a positive batch size and output budget below the context length.")
    selected, schema = load_inputs(args.data, args.smoke)
    if args.validate_only:
        print(f"Validated {len(selected)} text requests.")
        return
    run(args, selected, schema)


if __name__ == "__main__":
    main()
