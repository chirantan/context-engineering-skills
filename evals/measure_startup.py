#!/usr/bin/env python3
"""Measure synthetic startup text; this does not run an agent or measure billing."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_FILES = (
    "skills/resume-project-work/SKILL.md",
    "shared/model.md",
    "shared/adapters/markdown.md",
)
REPORT = ROOT / "evals/results/startup-tokens.json"


def block(label, text):
    return f"## {label}\n\n{text.strip()}\n"


def render(records):
    return "\n".join(block(record["id"], json.dumps(record, indent=2, ensure_ascii=False)) for record in records)


def payloads(fixture, archive_count):
    records = fixture["records"]
    by_id = {record["id"]: record for record in records}
    if len(by_id) != len(records):
        raise ValueError("duplicate fixture record identity")
    selected = [by_id[key] for key in fixture["selected_ids"]]
    required = set(fixture["required_ids"])
    if not required.issubset(record["id"] for record in selected):
        raise ValueError("selection omitted required evidence")
    for record in selected:
        for dependency in record.get("requires", []):
            if dependency not in fixture["selected_ids"]:
                raise ValueError(f"missing dependency: {dependency}")
    selected_text = render(selected)
    constraints = by_id["constraints-1"]["constraints"]
    if len(constraints) != 8 or not all(item in selected_text for item in constraints):
        raise ValueError("binding constraints missing from selected payload")
    archive = []
    for i in range(archive_count):
        note = fixture["archive_templates"][i % len(fixture["archive_templates"])]
        archive.append({"id": f"archive-{i + 1:03}", "status": "archived", "scope": "earlier completed work", **note})
    request = block("Current request", fixture["request"])
    protocols = "\n".join(block(path, (ROOT / path).read_text()) for path in PROTOCOL_FILES)
    configuration = block("Verified fixture mapping", json.dumps(fixture["configuration"], indent=2))
    return {
        "full": request + render(records + archive),
        "selected_records": request + selected_text,
        "routed": request + protocols + "\n" + configuration + "\n" + selected_text,
        "protocols": protocols,
        "configuration": configuration,
        "records_loaded": len(selected), "records_available": len(records) + len(archive),
        "constraints_retained": len(constraints),
    }


def measure():
    import tiktoken  # Optional measurement dependency, never needed by the skills.
    fixture_path = ROOT / "evals/fixtures/startup.json"
    fixture = json.loads(fixture_path.read_text())
    report = {
        "kind": "synthetic text-volume experiment; fixed author-selected routes",
        "tiktoken_version": importlib.metadata.version("tiktoken"),
        "source_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                          for path in (*PROTOCOL_FILES, "evals/fixtures/startup.json", "evals/measure_startup.py")},
        "retention_check": "All eight explicit constraints, all required record IDs and every selected record dependency are present unchanged. This is a structural check, not a model-comprehension score.",
        "limitations": [
            "Synthetic notes and predetermined routing; no model selected records or answered a task in this experiment.",
            "All-records replay is a deliberately simple baseline, not a comparison with another retrieval system.",
            "Includes full resume entrypoint, full record model, chosen local adapter, fixture mapping and selected records in the routed arm; full replay has no skill-instruction overhead.",
            "Established-store scenario. Initial setup, schema discovery, tool schemas/envelopes, host instructions, repeated tool turns, outputs, reasoning and preservation writes are excluded.",
            "Counts plain text using named encodings, not API billing, latency or Claude tokenization. No cross-model handoff benchmark was performed.",
            "Archive growth leaves the declared task unchanged. A different task or applicable constraint could require retrieving the archive.",
        ],
        "results": [],
    }
    for encoding in ("o200k_base", "cl100k_base"):
        tokenizer = tiktoken.get_encoding(encoding)
        for archive_count in (0, 10, 50):
            data = payloads(fixture, archive_count)
            counts = {key + "_tokens": len(tokenizer.encode(data[key]))
                      for key in ("full", "selected_records", "routed", "protocols", "configuration")}
            report["results"].append({
                "encoding": encoding, "archived_notes": archive_count,
                "records_loaded": data["records_loaded"], "records_available": data["records_available"],
                "constraints_retained": data["constraints_retained"], **counts,
                "reduction_percent": round(100 * (1 - counts["routed_tokens"] / counts["full_tokens"]), 2),
                "payload_sha256": {key: hashlib.sha256(data[key].encode()).hexdigest() for key in ("full", "routed")},
            })
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the recorded result without writing")
    parser.add_argument("--export", type=Path, help="write full and routed 50-note payloads to a NEW directory for inspection")
    args = parser.parse_args()
    report = measure()
    text = json.dumps(report, indent=2) + "\n"
    if args.check:
        if REPORT.read_text() != text:
            raise SystemExit("Measurement differs. Check source hashes and tokenizer version.")
    else:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(text)
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
        fixture = json.loads((ROOT / "evals/fixtures/startup.json").read_text())
        data = payloads(fixture, 50)
        for key in ("full", "routed"):
            (args.export / (key + ".md")).write_text(data[key])
    print(json.dumps({"verified": True, "results": report["results"]}, indent=2))


if __name__ == "__main__":
    main()
