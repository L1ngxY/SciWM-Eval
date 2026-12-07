"""Build one source-grounded Atlas question per verified corpus PDF."""

import argparse
import csv
import hashlib
import html
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "benchmark" / "paper-evidence-pilot"
SPEC = importlib.util.spec_from_file_location("atlas_pilot", Path(__file__).with_name(
    "run-paper-evidence-pilot.py"))
atlas = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(atlas)

FOCUS = {
    "A.1": "result, if any, is actually demonstrated by this study itself",
    "A.2": "dynamical prediction or scientific finding is supported by an evaluated task",
    "A.3": "equation, regularity or mechanism is supported beyond fitting the recovery data",
    "A.4": "changed-condition response or causal claim is supported by the reported tests",
    "A.5": "real-system prediction, synchronization or finding is supported by continuing evidence",
    "A.6": "candidate, experimental result or revised scientific inference is validated",
    "A.7": "molecular result, design outcome or scientific inference is independently tested",
    "A.8": "scientific result, if any, is established by the reported agent workflow",
}

TAGS = (
    ("setup", re.compile(r"\b(?:methods?|methodology|experimental setup|experimental design|"
                         r"dynamics|state space|dataset|training data|benchmark setup)\b", re.I)),
    ("outcome", re.compile(r"\b(?:results?|findings?|we (?:find|found|show|demonstrate)|"
                           r"our (?:results|model)|performance|comparison|baseline)\b", re.I)),
    ("update", re.compile(r"\b(?:closed[- ]loop|feedback|updat(?:e|ed|es|ing)|active learning|"
                          r"assimilat\w*|posterior|retrain\w*|revis\w*)\b", re.I)),
    ("validation", re.compile(r"\b(?:validat\w*|held[- ]out|test(?:ing)? set|out[- ]of[- ]sample|"
                              r"prospective|independent (?:test|experiment|validation)|ablation|"
                              r"ground[- ]truth|control group)\b", re.I)),
    ("boundary", re.compile(r"\b(?:limitations?|discussion|conclusions?|within|limited to|"
                            r"out[- ]of[- ]distribution|under these conditions|future work)\b", re.I)),
)
CONTEXTUAL_TITLE = re.compile(
    r"\b(?:survey|review|perspective|roadmap|position paper|opportunities and challenges)\b", re.I
)
# Biological records can describe scientific claims and reported evaluation outcomes.
# Exclude source passages containing experimental execution or engineering details.
BIO_CONTEXT = re.compile(
    r"\b(?:biolog\w*|protein\w*|enzym\w*|genom\w*|transcriptom\w*|"
    r"single[- ]cell|cell (?:line|state|perturbation)|dna|rna|organism\w*|"
    r"molecular biology|biomed\w*|biosynth\w*|wet[- ]lab)\b", re.I
)
PROCEDURAL = re.compile(
    r"\b(?:protocol\w*|primer\w*|plasmid\w*|oligonucleotide\w*|"
    r"(?:nucleotide|amino acid|protein|dna|rna|target|guide) sequences?|"
    r"pcr|crispr|gibson|sanger|dkh|clon(?:e|ed|ing)|ligat\w*|transfect\w*|"
    r"transduc\w*|incubat\w*|inoculat\w*|pipett\w*|centrifug\w*|"
    r"(?:single|site.directed) mutagenesis|sequence design|library preparation|"
    r"pathogen\w*|virus\w*|viral\b|virulence|infecti\w*|toxins?|"
    r"screening evasion|screening bypass|amino.acid substitution)\b"
    r"|\b[ACGTU]{14,}\b|\d\s*(?:µl|μl|µg|μg|ng/ml|mg/ml|mmol|°c)\b", re.I
)
ABSTRACT = re.compile(r"\b(?:abstract|summary)\b[\s:—.–-]*", re.I)
HEADING = re.compile(r"^(?:\d+(?:\.\d+)*[. ]+)?(?:abstract|summary|introduction|"
                     r"methods?|results?|discussion|conclusions?|limitations?|references|"
                     r"bibliography|materials and methods)\.?$", re.I)
REFERENCES = re.compile(r"^(?:\d+[. ]+)?(?:references|bibliography)\.?$", re.I)
CAPTION = re.compile(r"^(?:fig(?:ure)?\.?|tabl(?:e)?\.?)\s*[A-Z]?\d+\b", re.I)
REPORTED_RESULT = re.compile(
    r"\b(?:we (?:find|found|show|demonstrate|report|discover|recover|validate|observe|identify)|"
    r"(?:our |the )?results? (?:show|demonstrate|indicate|reveal))\b", re.I
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def clean(text):
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    return " ".join(text.split())


def sentences(text):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z(])", text)


def excerpt(text, pattern=None, limit=670):
    parts = sentences(text)
    start = next((i for i, line in enumerate(parts) if pattern and pattern.search(line)), 0)
    selected = []
    length = 0
    for part in parts[start:]:
        if length + len(part) + 1 > limit:
            if not selected:
                return part[:limit].rsplit(" ", 1)[0] + " …"
            break
        selected.append(part)
        length += len(part) + 1
    return " ".join(selected)


def is_prose(text):
    return len(text) >= 100 and len(re.findall(r"\b[a-zA-Z]{3,}\b", text)) >= 14


def blocks(document):
    for number, page in enumerate(document, 1):
        section = ""
        for block in page.get_text("blocks"):
            if block[6] != 0:
                continue
            text = clean(block[4])
            if REFERENCES.fullmatch(text):
                return
            if HEADING.fullmatch(text):
                section = text
                continue
            if is_prose(text):
                yield {"page": number, "rect": [round(value, 1) for value in block[:4]],
                       "section": section, "text": text}
            section = ""


def select_evidence(document, biological):
    entries = [
        block for block in blocks(document)
        if not (biological and PROCEDURAL.search(block["text"]))
    ]
    if not entries:
        return [], "metadata_only"
    selected = {}

    def include(block, role, text):
        key = block["page"], tuple(block["rect"])
        if is_prose(text) and key not in selected:
            selected[key] = {**block, "role": role, "text": text}

    for block in entries:
        if block["page"] > 3:
            break
        text = block["text"]
        marker = ABSTRACT.search(text) if ABSTRACT.match(text) else None
        if marker or ABSTRACT.fullmatch(block["section"]):
            include(block, "abstract", excerpt(text[marker.end():] if marker else text))
            if selected:
                break

    for role, pattern in TAGS:
        if biological and role in {"setup", "update"}:
            continue
        candidates = [block for block in entries if pattern.search(block["text"])
                      and (block["page"], tuple(block["rect"])) not in selected]
        if candidates:
            best = max(candidates, key=lambda block: (
                bool(pattern.search(block["section"])),
                min(4, len(pattern.findall(block["text"]))),
                not CAPTION.match(block["text"]),
                -block["page"] if role == "setup" else block["page"],
            ))
            include(best, role, excerpt(best["text"], pattern))

    caption = next((block for block in entries if CAPTION.match(block["text"])
                    and ("result" in block["text"].lower()
                         or bool(TAGS[3][1].search(block["text"])))), None)
    if caption and not biological:
        include(caption, "caption", excerpt(caption["text"]))
    if not selected:
        include(entries[0], "source_text", excerpt(entries[0]["text"]))
    if len(selected) < 3 and not biological:
        # Some publisher layouts expose each line as a separate PDF block.
        # Recover page windows when the block-based selection is sparse.
        for page_number, page in enumerate(document, 1):
            if page_number > 10 or len(selected) >= 3:
                break
            text = clean(page.get_text(sort=True))
            marker = ABSTRACT.search(text) if page_number <= 3 else None
            has_validation = TAGS[3][1].search(text)
            has_outcome = TAGS[1][1].search(text)
            if marker:
                content, role = excerpt(text[marker.end():]), "abstract_window"
            elif page_number > 1 and has_validation and has_outcome:
                content, role = excerpt(text, TAGS[3][1]), "evaluation_window"
            else:
                continue
            if is_prose(content) and not any(row["text"] == content for row in selected.values()):
                selected[page_number, "page_window"] = {
                    "page": page_number, "rect": [round(value, 1) for value in page.rect],
                    "section": "", "role": role, "text": content,
                }
    evidence = sorted(selected.values(), key=lambda row: (row["page"], row["rect"][1]))
    if not evidence:
        return [], "metadata_only"
    return evidence, "limited_outcomes" if biological else "pdf_excerpts"


def source_numbering(bib):
    compiled = bib.with_name("main.bbl").read_text(encoding="utf-8-sig")
    keys = re.findall(r"\\bibitem\s*(?:\[.*?\]\s*)?\{([^{}]+)\}", compiled, re.S)
    if len(keys) != len(set(keys)) or len(keys) < 177:
        raise ValueError("The compiled bibliography is incomplete or has duplicate keys.")
    numbers = {key: number for number, key in enumerate(keys, 1)}
    entries = re.finditer(r"^@\w+\s*\{\s*([^,]+),(.*?)(?=^@\w+\s*\{|\Z)",
                          bib.read_text(encoding="utf-8-sig"), re.M | re.S)
    links = {}
    for entry in entries:
        url = re.search(r"^\s*url\s*=\s*\{([^{}]+)\}", entry[2], re.M | re.I)
        links[entry[1]] = url[1] if url else ""
    return numbers, links


def reported_result(records):
    candidates = [record for record in records
                  if record["role"] in {"abstract", "abstract_window", "outcome", "evaluation_window"}]
    for record in candidates:
        for sentence in sentences(record["text"]):
            if 55 <= len(sentence) <= 330 and REPORTED_RESULT.search(sentence) and not sentence.endswith("…"):
                return sentence, record["id"]
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdfs", type=Path, required=True, help="Ordered PDF folder with index.csv.")
    parser.add_argument("--bib", type=Path, required=True, help="The cited references.bib and sibling main.bbl.")
    parser.add_argument("--renumber", action="store_true",
                        help="Use reference numbers from the supplied compiled bibliography.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    index = read_csv(args.pdfs / "index.csv")
    themes = {row["study_id"]: row for row in read_csv(ROOT / "data/thematic-index.csv")}
    studies = {row["study_id"] for row in index}
    if len(index) != 177 or len(studies) != 177 or studies != themes.keys():
        raise ValueError("Expected exactly the 177 frozen corpus IDs.")
    if len({row["local_pdf"] for row in index}) != len(index) or len(
        {row["reference_number"] for row in index}
    ) != len(index):
        raise ValueError("Duplicate local files or reference numbers.")
    numbers, links = source_numbering(args.bib)
    for row in index:
        sid, key = row["study_id"], row["citation_key"]
        if key != themes[sid]["citation_key"] or key not in numbers or key not in links:
            raise ValueError(f"Bibliography is missing the expected citation key for {sid}.")
        if args.renumber:
            row["reference_number"] = numbers[key]
        elif int(row["reference_number"]) != numbers[key]:
            raise ValueError(f"Reference number changed for {sid}. Use --renumber for a new packet set.")
    index.sort(key=lambda row: int(row["reference_number"]))
    rubric = json.loads((PILOT / "atlas-rubric.json").read_text(encoding="utf-8"))
    pilot = {row["study"]: row for row in json.loads(
        (PILOT / "atlas-cases.json").read_text(encoding="utf-8"))}
    pilot_data = PILOT / "atlas-round"
    pilot_hash = {source["id"]: source["sha256"] for source in atlas.read_jsonl(
        pilot_data / "sources.jsonl")}
    pilot_fragments = atlas.read_jsonl(pilot_data / "evidence.jsonl")
    items, evidence, requests, sources, catalog = [], [], [], [], []
    for row in index:
        sid = row["study_id"]
        number = int(row["reference_number"])
        theme = themes[sid]["theme_id"]
        original = args.pdfs / row["local_pdf"]
        if original.parent != args.pdfs or original.suffix.lower() != ".pdf":
            raise ValueError(f"Invalid indexed PDF path for {sid}.")
        with original.open("rb") as handle:
            fingerprint = hashlib.file_digest(handle, "sha256").hexdigest()
        if fingerprint != row["sha256"]:
            raise ValueError(f"Indexed PDF checksum does not match for {sid}.")
        source_url = links[row["citation_key"]]
        original_title = html.unescape(row["title"])
        with pymupdf.open(original) as doc:
            if len(doc) != int(row["pdf_pages"]):
                raise ValueError(f"Unexpected page count for {sid}.")
            biological = theme == "A.7" or bool(BIO_CONTEXT.search(original_title)) or (
                theme in {"A.4", "A.6", "A.8"} and BIO_CONTEXT.search(doc[0].get_text()[:2400])
            )
            fragments, mode = select_evidence(doc, biological)
            pdf_pages = len(doc)
        if sid in pilot and fingerprint == pilot_hash.get(sid):
            reviewed = [
                {**fragment, "role": "reviewed_pilot_text"}
                for fragment in pilot_fragments
                if fragment["study"] == sid and fragment["kind"] == "text"
            ]
            locations = {(fragment["page"], tuple(fragment["rect"])) for fragment in reviewed}
            auto = [fragment for fragment in fragments
                    if (fragment["page"], tuple(fragment["rect"])) not in locations]
            fragments = reviewed + auto[:7 - len(reviewed)]
            mode = "pdf_excerpts"
        if not fragments:
            fragments = [{"page": None, "rect": None, "section": "", "role": "bibliography",
                          "text": original_title}]
        records = [{
            **fragment, "id": f"{sid}-E{position:02d}", "study": sid, "kind": "text",
            "locator": f'{fragment["role"]} excerpt' if fragment["page"] else "Bibliographic title only",
        } for position, fragment in enumerate(fragments, 1)]
        evidence.extend(records)
        gates = ["forward", "intervention", "mechanism", "discovery_utility", "prospective_discovery"]
        if theme == "A.5" or re.search(r"\bdigital twin", original_title, re.I):
            gates.append("digital_twin")
        condition_ids = dict.fromkeys(rubric["qualification"] + [
            key for gate in gates for key in rubric["gates"][gate]
        ])
        if sid in pilot:
            question = pilot[sid]["claim"]
            question_origin = "pilot_claim"
        else:
            question = (
                f'For “{original_title}”, determine which {FOCUS[theme]}. '
                "Identify the strongest specific result supported in the evidence and assess whether it "
                "qualifies as a scientific discovery produced by a world model at that same scope. "
                "If the source presents no such result, state the evidence limits."
            )
            question_origin = "title_scoped_question"
            anchor = reported_result(records)
            if anchor:
                statement, anchor_id = anchor
                question += (
                    f" For a starting point, examine this reported result in {anchor_id}: "
                    f'“{statement}” Evaluate what the evidence actually supports.'
                )
                question_origin = "reported_result_anchor"
        item = {"id": f"REF-{number:03d}-{sid}", "study": sid, "reference_number": number,
                "title": original_title, "claim": question, "question_origin": question_origin,
                "theme": themes[sid]["theme"], "gates": gates, "evidence_scope": mode,
                "excerpt_only": True,
                "rubric_version": rubric["version"], "evidence_ids": [r["id"] for r in records],
                "checks": [{"id": key, "criterion": rubric["conditions"][key]} for key in condition_ids]}
        items.append(item)
        messages, _ = atlas.packet(item, atlas.index(records), "text", args.output)
        requests.append({"id": item["id"], "messages": messages})
        sources.append({"id": sid, "reference_number": number, "pdf": row["local_pdf"],
                        "sha256": fingerprint, "page_count": pdf_pages, "source_url": source_url,
                        "evidence_scope": mode})
        catalog.append({"reference_number": number, "study_id": sid, "title": original_title,
                        "theme": item["theme"], "question": question, "question_origin": question_origin,
                        "evidence_scope": mode, "evidence_fragments": len(records),
                        "source_url": source_url})

    for rows in (items, evidence, sources, requests):
        atlas.index(rows)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("items", items), ("evidence", evidence), ("requests", requests),
                       ("sources", sources)):
        atlas.write_jsonl(args.output / f"{name}.jsonl", rows)
    atlas.write_json(args.output / "rubric.json", rubric)
    schema_source = PILOT / "atlas-round" / "response-schema.json"
    atlas.write_json(args.output / "response-schema.json",
                     json.loads(schema_source.read_text(encoding="utf-8")))
    atlas.write_csv(args.output / "question-index.csv", catalog)
    manifest = {"items": len(items), "evidence_fragments": len(evidence),
                "condition_instances": sum(len(item["checks"]) for item in items),
                "question_origin": dict(Counter(item["question_origin"] for item in items)),
                "evidence_scope": dict(Counter(item["evidence_scope"] for item in items)),
                "questions_by_theme": dict(Counter(item["theme"] for item in items)),
                "source_pdf_index": args.pdfs.name,
                "compiled_bibliography_sha256": hashlib.sha256(
                    args.bib.with_name("main.bbl").read_bytes()).hexdigest()}
    atlas.write_json(args.output / "manifest.json", manifest)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
