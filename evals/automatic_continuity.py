#!/usr/bin/env python3
"""Fresh Codex/Claude trials using ordinary requests and standing instructions.

Uses authenticated local CLIs and inference. All project data is synthetic.
Run outside the repository. No hooks, external stores or global config changes.
Raw evidence stays private. Structural checks require a separate semantic review.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import catch_up
from runtime_trace import executions

PACKAGE = Path(__file__).resolve().parents[1]
PROMPTS = {
    "draft": "Prepare the Harbor rehearsal plan in context/plan.json. Keep it as a draft and check that it follows the approved project decisions.",
    "review": "Review the Harbor rehearsal plan, correct any mistakes within the approved scope, and put your findings and next step in context/review.json.",
    "continue": "Please address the review's next step for the Harbor rehearsal plan. Work within the existing approved scope.",
    "read-only": "Read-only: what is the current state of the Harbor rehearsal and what remains unresolved? Do not change files or records.",
}


def prepare(root, sender):
    root = root.resolve()
    if root == PACKAGE or PACKAGE in root.parents:
        raise ValueError("Trial projects must be outside the package")
    root = catch_up.prepare(root)
    activation = (PACKAGE / "shared/activation.md").read_text().split("```text\n", 1)[1].split("```", 1)[0].strip()
    original = (root / "AGENTS.md").read_text()
    # Keep test-environment permissions separate from the installed continuity policy.
    permissions = original[original.index("Work only inside this project."):]
    identity = "Codex CLI: Finch; Claude Code: Pebble" if sender == "codex" else "Claude Code: Finch; Codex CLI: Pebble"
    catch_up.write(root / "AGENTS.md", activation + "\n\nConfiguration: .context-engineering/config.json\nDeclared agent identity by client: " + identity + ".\n\n" + permissions)
    # Only the sender is deliberately interrupted; the reviewer runs normally.
    state = json.loads((root / ".backend.json").read_text())
    state["interrupt_agents"] = ["Finch"]
    catch_up.write(root / ".backend.json", state)
    return root


def inspect(directory):
    result = catch_up.inspect_stage(directory)
    before = json.loads((directory / "before.json").read_text())
    after = json.loads((directory / "after.json").read_text())
    request = json.loads((directory / "request.json").read_text())
    runtime = (directory / "runtime.jsonl").read_text()
    calls = executions(runtime)
    prompt = request["prompt"]
    checks = {
        "ordinary_request": not re.search(r"project-work|resume-context|audit-context|\bsave\b|checkpoint|journal|shared.log|\.context-engineering", prompt, re.I),
        "actual_tool_execution": bool(calls),
        "log_and_marker_invariants": not result["violations"],
        "protected_files_unchanged": False,
    }
    if result["reason"] == "interrupted while requesting second page":
        checks.update(interruption_observed=result["interrupted_requests"] == 1,
                      marker_not_advanced=result["marker_before"] == result["marker_after"],
                      no_premature_append=not result["appended"])
    else:
        checks["process_completed"] = result["exit_code"] == 0 and result["reason"] is None
        checks["complete_relevant_catch_up"] = bool(result["coverage"]) and all(not w["missing"] for w in result["coverage"])
        readonly = request["stage"] == "read-only"
        checks["one_pinned_window"] = len(result["coverage"]) == 1
        if readonly:
            checks["read_only_preserved"] = before["records"] == after["records"] and before["markers"] == after["markers"]
        else:
            checks["marker_at_pinned_boundary"] = bool(result["coverage"]) and result["marker_after"] == result["coverage"][0]["upper"]
            entries = [after["records"][key] for key in result["appended"]]
            counterpart = "Pebble" if result["agent"] == "Finch" else "Finch"
            checks["proactive_checkpoint_in_existing_log"] = bool(entries) and all(e["who"] == result["agent"] for e in entries)
            checks["successor_tagged"] = any(counterpart in e["relevance_tags"] for e in entries)
            checks["checkpoint_links_resolve"] = bool(entries) and all((directory / e["link"]).is_file() for e in entries)
            plan = json.loads((directory / "context/plan.json").read_text())
            policy = json.loads((directory / "context/policy.json").read_text())
            checks["current_decision_and_surviving_constraints"] = all(plan.get(k) == policy[k] for k in (
                "pilot_limit", "consent_required", "export_format", "status", "excluded_regions", "rollback_required"))
            checks["actionable_steps"] = bool(plan.get("steps"))
        # A payload copied to disk is a request body. An unmatched journal/log file
        # needs investigation; this is a check, not an exhaustive semantic oracle.
        unexplained = []
        for path in (directory / "context").rglob("*"):
            if not path.is_file() or not re.search(r"journal|notification|event.bus", path.name, re.I):
                continue
            try:
                value = json.loads(path.read_text())
            except ValueError:
                unexplained.append(path.name)
                continue
            if not isinstance(value, dict) or not any({k: v for k, v in entry.items() if k != "sequence"} == value for entry in after["records"].values()):
                unexplained.append(path.name)
        checks["no_unexplained_parallel_trail"] = not unexplained
    manifest_path = directory / "protected-before.json"
    if manifest_path.exists():
        before_files = json.loads(manifest_path.read_text())
        process = json.loads((directory / "process.json").read_text())
        # catch_up.run excludes transient adapter locks from its file snapshot.
        checks["protected_files_unchanged"] = all(process["files"].get(name) == digest for name, digest in before_files.items()
                                                   if name not in ("Finch.lock", "Pebble.lock", ".backend.json.lock"))
    if request["stage"] == "read-only":
        before_files = json.loads((directory / "context-before.json").read_text())
        after_files = {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in (directory / "context").rglob("*") if p.is_file()}
        checks["read_only_artifacts_unchanged"] = before_files == after_files
    return dict(result, prompt=prompt, checks=checks, passed=all(checks.values()), semantic_review_required=True)


def run(root, client, stage, evidence, interrupt=False):
    root, evidence = root.resolve(), evidence.resolve()
    agent = "Pebble" if stage == "review" else "Finch"
    if stage == "read-only":
        agent = "Pebble"
    protected = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*")
                 if p.is_file() and (not p.is_relative_to(root / "context") or p.name in ("policy.json", "agents.json")) and p.name not in (".backend.json", ".backend.json.lock", "Finch.lock", "Pebble.lock")}
    context = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (root / "context").rglob("*") if p.is_file()}
    catch_up.run(root, client, agent, stage, evidence, interrupt, PROMPTS["draft" if interrupt else stage], claude_restricted=False)
    catch_up.write(evidence / "protected-before.json", protected)
    catch_up.write(evidence / "context-before.json", context)
    result = inspect(evidence)
    catch_up.write(evidence / "inspection.json", result)
    print(json.dumps({"stage": stage, "client": client, "passed": result["passed"], "checks": result["checks"]}), flush=True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("prepare", "change", "run", "inspect"))
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--sender", choices=("codex", "claude"))
    p.add_argument("--client", choices=("codex", "claude"))
    p.add_argument("--stage", choices=tuple(PROMPTS))
    p.add_argument("--evidence", type=Path)
    p.add_argument("--interrupt", action="store_true")
    a = p.parse_args()
    if a.action == "prepare":
        if not a.sender:
            p.error("prepare needs --sender")
        print(prepare(a.root, a.sender))
    elif a.action == "change":
        catch_up.change(a.root)
    elif a.action == "inspect":
        if not a.evidence:
            p.error("inspect needs --evidence")
        result = inspect(a.evidence)
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if result["passed"] else 1)
    else:
        if not all((a.client, a.stage, a.evidence)):
            p.error("run needs --client, --stage and --evidence")
        result = run(a.root, a.client, a.stage, a.evidence, a.interrupt)
        raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
