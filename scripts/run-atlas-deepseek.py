"""Annotate the Atlas questions with DeepSeek-V4.1-Flash via the Responses API."""

import argparse
import getpass
import http.client
import json
import sys
import tempfile
import time
import warnings
from importlib import import_module
from pathlib import Path


shared = import_module("run-atlas-hpc")
atlas = shared.atlas
ROOT = Path(__file__).resolve().parents[1]
HOST = "api.deepseek.com"
MODEL = "deepseek-flash"
INPUT_FILES = ("items.jsonl", "requests.jsonl", "response-schema.json", "rubric.json")


class APIError(Exception):
    def __init__(self, message, *, retryable=False, fatal=False):
        super().__init__(message)
        self.retryable = retryable
        self.fatal = fatal


def post(key, payload):
    connection = http.client.HTTPSConnection(HOST, timeout=150)
    try:
        connection.request("POST", "/responses", json.dumps(payload, ensure_ascii=False).encode(),
                           {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        response = connection.getresponse()
        body = response.read()
    except (OSError, http.client.HTTPException) as error:
        raise APIError(f"Connection failed ({type(error).__name__}).", retryable=True) from None
    finally:
        connection.close()
    if response.status != 200:
        status = response.status
        retryable = status in (408, 429) or 500 <= status <= 599
        raise APIError(f"HTTP {status} from DeepSeek.", retryable=retryable,
                       fatal=not retryable and status < 500)
    return json.loads(body)


def annotate(item, messages, schema, key, max_tokens):
    payload = {
        "model": MODEL,
        "input": messages,
        "reasoning": {"effort": "none"},
        "max_output_tokens": max_tokens,
        "text": {"format": {"type": "json_schema", "name": "atlas_judgments",
                            "schema": shared.item_schema(schema, item)}},
    }
    for attempt in range(3):
        try:
            response = post(key, payload)
            if response.get("status") != "completed":
                details = response.get("incomplete_details") or {}
                reason = details.get("reason") or response.get("status")
                if reason == "max_output_tokens" and payload["max_output_tokens"] == max_tokens:
                    payload["max_output_tokens"] = max_tokens * 2
                    raise APIError("Response reached the output limit.", retryable=True)
                raise APIError(f"Unusable response ({reason}).")
            raw = "".join(part["text"] for entry in response["output"]
                          if entry["type"] == "message" for part in entry["content"]
                          if part["type"] == "output_text")
            checks = shared.validate_checks(item, raw)
            return {"id": item["id"], "checks": checks, "backend": "deepseek",
                    "model": MODEL, "reported_model": response.get("model"),
                    "visible_evidence": item["evidence_ids"], "response_id": response["id"],
                    "usage": response.get("usage"), "attempts": attempt + 1}
        except (APIError, ValueError, KeyError, TypeError) as error:
            if attempt == 2 or isinstance(error, APIError) and not error.retryable:
                raise
            time.sleep(2 ** attempt)


def run(args, selected, schema):
    output = args.output
    completed_dir, errors_dir = output / "per-item", output / "errors"
    completed_dir.mkdir(parents=True, exist_ok=True)
    errors_dir.mkdir(exist_ok=True)
    metadata = output / "run-config.json"
    config = {
        "endpoint": f"https://{HOST}/responses", "model": MODEL,
        "expected_model_version": "DeepSeek-V4.1-Flash-1017", "reasoning_effort": "none",
        "max_output_tokens": args.max_output_tokens,
        "truncation_retry_max_output_tokens": args.max_output_tokens * 2,
        "inputs": {name: shared.sha256(args.data / name) for name in INPUT_FILES},
    }
    if metadata.exists():
        if json.loads(metadata.read_text(encoding="utf-8")) != config:
            raise SystemExit("Run configuration changed. Choose a new --output directory.")
    else:
        shared.atomic_json(metadata, config)

    completed, pending = {}, []
    for item, messages in selected:
        item_id = item["id"]
        path = completed_dir / f"{item_id}.json"
        if not path.exists():
            pending.append((item, messages))
            continue
        answer = json.loads(path.read_text(encoding="utf-8"))
        if answer["id"] != item_id or answer["model"] != MODEL:
            raise SystemExit(f"Saved response has the wrong item or model: {path}")
        shared.validate_checks(item, json.dumps({"checks": answer["checks"]}))
        completed[item_id] = answer

    print(f"Selected {len(selected)} questions, {len(completed)} saved, {len(pending)} pending.", flush=True)
    if pending:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                key = getpass.getpass("DeepSeek API Key (hidden): ").strip()
            except (getpass.GetPassWarning, EOFError):
                raise SystemExit("Run this script in an interactive terminal for hidden input.") from None
        if not key or not key.isascii() or any(character.isspace() for character in key):
            raise SystemExit("Enter a valid API Key in the hidden prompt.")
        for item, messages in pending:
            item_id = item["id"]
            error_path = errors_dir / f"{item_id}.json"
            try:
                answer = annotate(item, messages, schema, key, args.max_output_tokens)
            except (APIError, ValueError, KeyError, TypeError) as error:
                message = str(error) if isinstance(error, APIError) else f"Invalid result ({type(error).__name__})."
                shared.atomic_json(error_path, {"id": item_id, "error": message})
                print(f"{item_id}: {message} See errors/.", flush=True)
                if isinstance(error, APIError) and (error.fatal or error.retryable):
                    break
                continue
            shared.atomic_json(completed_dir / f"{item_id}.json", answer)
            completed[item_id] = answer
            error_path.unlink(missing_ok=True)
            print(f"Saved {item_id} ({len(completed)}/{len(selected)}).", flush=True)

    report_dir = output / "smoke" if args.smoke else output
    report_dir.mkdir(exist_ok=True)
    response_path = report_dir / "responses.jsonl"
    atlas.write_jsonl(response_path, [completed[item["id"]] for item, _ in selected
                                     if item["id"] in completed])
    if len(completed) != len(selected):
        raise SystemExit(f"{len(completed)}/{len(selected)} valid. Rerun the same command to resume.")
    if args.smoke:
        with tempfile.TemporaryDirectory() as temp:
            subset = Path(temp)
            atlas.write_jsonl(subset / "items.jsonl", [item for item, _ in selected])
            (subset / "rubric.json").write_bytes((args.data / "rubric.json").read_bytes())
            atlas.report_atlas(subset, response_path, report_dir)
    else:
        atlas.report_atlas(args.data, response_path, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "benchmark" / "atlas-corpus-177")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--smoke", action="store_true", help="Run only the three reviewed pilot questions.")
    parser.add_argument("--validate-only", action="store_true", help="Check all selected inputs locally.")
    parser.add_argument("--max-output-tokens", type=int, default=3000)
    args = parser.parse_args()
    if not 1 <= args.max_output_tokens <= 196608:
        parser.error("--max-output-tokens must be between 1 and 196608 for the truncation retry.")
    if args.output is None:
        args.output = ROOT / "results" / "atlas-deepseek"
    selected, schema = shared.load_inputs(args.data, args.smoke)
    if args.validate_only:
        print(f"Validated {len(selected)} questions with {sum(len(item['checks']) for item, _ in selected)} checks.")
        return
    run(args, selected, schema)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Rerun the same command to resume from the saved items.", file=sys.stderr)
        sys.exit(130)
