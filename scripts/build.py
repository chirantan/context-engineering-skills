#!/usr/bin/env python3
"""Build self-contained, deterministic skill archives from an explicit allowlist."""
import argparse
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ("resume-context", "save", "audit-context", "second-opinion")
PRINCIPLES = ("principle-consult-current-sources", "principle-preserve-decisions-and-scope", "principle-surface-conflicts", "principle-make-uncertainty-actionable", "principle-leave-work-verifiable")
NAMES = WORKFLOWS + ("project-work",) + PRINCIPLES
REFERENCES = ("activation.md", "handoff.md", "second-opinion.md", "principles.md", "setup.md", "model.md", "records.md", "adapters/notion.md", "adapters/markdown.md", "adapters/custom.md")
PUBLIC_FILES = (
    "docs/notion-sync.md", "docs/automatic-continuity.md",
    "docs/ci/validate.yml", "docs/try-it.md", "docs/use-cases.md", "docs/second-opinion.md", "docs/chat-apps.md",
    "scripts/build.py", "scripts/configure.py", "scripts/handoff.py", "tests/test_handoff.py",
    "docs/clients/codex.md", "docs/clients/claude.md", "docs/continuity.md", "docs/usage-evidence.md",
    "evals/continuity.py", "evals/catch_up.py", "evals/second_opinion.py", "evals/runtime_trace.py", "evals/automatic_continuity.py", "tests/test_automatic_continuity.py", "tests/test_package.py", "tests/test_fixture.py", "tests/test_second_opinion_eval.py",
    "evals/README.md", "evals/cases.json", "evals/fixture_store.py",
    "docs/quality.md", "docs/source-audit.md", "docs/test-results.md",
    "docs/get-started.md", "docs/development.md", "docs/warm-start-evidence.md",
    "evals/measure_startup.py", "evals/fixtures/startup.json",
)
# Immutable behavioral evidence keeps the workflow names used in those trials.
BASELINE_WORKFLOWS = ("resume-project-work", "preserve-project-knowledge", "audit-context-integrity")
PUBLIC_RESULTS = tuple(f"evals/results/{name}{suffix}.json" for name in BASELINE_WORKFLOWS for suffix in ("", "-additional", "-regression")) + (
    "evals/results/preserve-timeout-trace.json", "evals/results/preserve-concurrency-trace.json", "evals/results/assessment.json",
    "evals/results/preserve-final-store.json", "evals/results/resume-script-regression.json",
    "evals/results/startup-tokens.json", "evals/results/startup-tokens-before-rename.json", "evals/results/readme-verification.json",
    "evals/results/startup-tokens-before-unified-log.json",
    "evals/results/startup-tokens-before-catch-up.json",
    "evals/results/startup-tokens-before-automatic.json",
    "evals/results/continuity-extension.json", "evals/results/continuity-failures.json",
    "evals/results/interrupted-catch-up.json",
    "evals/results/automatic-continuity.json",
)
DISPLAY = {
    "project-work": ("Project Work", "Keep ongoing work coherent across agents and tools"),
    "principle-consult-current-sources": ("Consult Current Sources", "Ground the next action in current owning sources"),
    "principle-preserve-decisions-and-scope": ("Preserve Decisions and Scope", "Carry approved choices and surviving constraints"),
    "principle-surface-conflicts": ("Surface Conflicts", "Expose conflicting authority and overlapping edits"),
    "principle-make-uncertainty-actionable": ("Make Uncertainty Actionable", "Turn missing evidence into precise next actions"),
    "principle-leave-work-verifiable": ("Leave Work Verifiable", "Leave artifacts and evidence a successor can check"),
    "resume-context": ("Resume Context", "Resume from current evidence and unfinished work"),
    "save": ("Save", "Save useful work with verified recovery steps"),
    "audit-context": ("Audit Context", "Check context health, coverage and safe repairs"),
    "second-opinion": ("Second Opinion", "Ask another agent and bring back a checked answer"),
}


def read_safe(path):
    if path.is_symlink():
        raise ValueError(f"symlink input is not allowed: {path.name}")
    return path.read_bytes()


def privacy_check(name, data):
    text = data.decode("utf-8")
    patterns = (r"/" + r"Users/", r"/" + r"home/[^/]+/", r"codex://" + r"threads/", r"collection://[a-f0-9-]{20,}",
                r"https://(?:app\.)?notion\.(?:so|com)/(?:p/)?[a-f0-9-]{32,}",
                r"\bsk-[A-Za-z0-9_-]{20,}", r"(?i)bearer\s+[A-Za-z0-9._-]{20,}")
    if any(re.search(p, text) for p in patterns):
        raise ValueError(f"possible private data in {name}")


def archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            handle.writestr(info, data)
    return stream.getvalue()


def build(root=ROOT, check=False):
    root = Path(root).absolute()
    # Preflight every output before generating or overwriting anything. This
    # rejects ordinary path redirection; it is not a concurrent-filesystem lock.
    output_dir = root / "dist"
    for path in (output_dir, *output_dir.parents):
        if path.is_symlink():
            raise ValueError("symlink output directory component is not allowed")
    for name in (*[name + ".zip" for name in NAMES], "continuity-skills.zip", "SHA256SUMS"):
        if (output_dir / name).is_symlink():
            raise ValueError("symlink output is not allowed")
    for folder in ("skills", "shared", "scripts", "docs", "tests", "evals"):
        base = root / folder
        if base.is_symlink() or any(p.is_symlink() for p in base.rglob("*")):
            raise ValueError(f"symlink input under {folder}")
    artifacts, bundle, generated = {}, {}, {}
    for name in NAMES:
        skill_root = root / "skills" / name
        files = {"SKILL.md": read_safe(skill_root / "SKILL.md"), "LICENSE": read_safe(root / "LICENSE")}
        if name not in PRINCIPLES:
            for ref in REFERENCES:
                files["references/" + ref] = read_safe(root / "shared" / ref)
            for helper in ("configure.py", "handoff.py"):
                files["scripts/" + helper] = read_safe(root / "scripts" / helper)
            for leaf in PRINCIPLES:
                body = read_safe(root / "skills" / leaf / "SKILL.md").decode().split("---", 2)[2].lstrip()
                files["references/principles/" + leaf + ".md"] = body.encode()
        if name == "project-work":
            for workflow in WORKFLOWS:
                body = read_safe(root / "skills" / workflow / "SKILL.md").decode().split("---", 2)[2].lstrip()
                files["references/workflows/" + workflow + ".md"] = body.replace("](references/", "](../").encode()
        display, short = DISPLAY[name]
        metadata = {"display_name": display, "short_description": short,
                    "default_prompt": f"Use ${name} for the current project work within the authorized scope."}
        files["agents/openai.yaml"] = ("interface:\n" + "".join(f"  {k}: {json.dumps(v)}\n" for k, v in metadata.items())).encode()
        skill = files["SKILL.md"].decode()
        match = re.match(r"\A---\nname: ([a-z0-9-]+)\ndescription: (.+)\nlicense: MIT\n---\n", skill)
        if not match or match[1] != name or len(match[2]) > 1024:
            raise ValueError(f"invalid frontmatter in {name}")
        if len(skill.split()) > 1200:
            raise ValueError(f"entrypoint exceeds package budget: {name}")
        if "notion" in skill.lower():
            raise ValueError(f"vendor detail in core entrypoint: {name}")
        for relative, data in files.items():
            privacy_check(relative, data)
            if relative.endswith(".md"):
                for target in re.findall(r"\]\(([^)]+)\)", data.decode()):
                    if "://" in target or target.startswith("#"):
                        continue
                    # Paths are relative to the containing document, never to CWD.
                    from posixpath import normpath, join, dirname
                    normalized = normpath(join(dirname(relative), target.split("#")[0]))
                    if normalized not in files:
                        raise ValueError(f"broken reference: {relative} -> {target}")
            if relative != "SKILL.md":
                generated[skill_root / relative] = data
        allowed = set(files)
        for path in skill_root.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"symlink in skill: {path}")
            if path.is_file() and path.relative_to(skill_root).as_posix() not in allowed:
                raise ValueError(f"unexpected file in skill: {path}")
        prefixed = {f"{name}/{k}": v for k, v in files.items()}
        artifacts[f"{name}.zip"] = archive(prefixed)
        bundle.update({"skills/" + k: v for k, v in prefixed.items()})
    bundle["README.md"] = read_safe(root / "README.md")
    bundle["LICENSE"] = read_safe(root / "LICENSE")
    bundle[".gitignore"] = read_safe(root / ".gitignore")
    # Exact paths prevent an unrelated JSON or note from entering a public archive.
    for relative in PUBLIC_FILES + tuple("shared/" + ref for ref in REFERENCES):
        bundle[relative] = read_safe(root / relative)
    for relative in PUBLIC_RESULTS:
        if (root / relative).is_file():
            bundle[relative] = read_safe(root / relative)
    for name, data in bundle.items():
        privacy_check(name, data)
    artifacts["continuity-skills.zip"] = archive(bundle)
    sums = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(artifacts.items()))
    artifacts["SHA256SUMS"] = sums.encode()
    for path, data in generated.items():
        if check:
            if not path.is_file() or read_safe(path) != data:
                raise ValueError(f"generated file out of date: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    for name, data in artifacts.items():
        path = root / "dist" / name
        if check:
            if not path.is_file() or read_safe(path) != data:
                raise ValueError(f"archive out of date: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.is_symlink():
                raise ValueError("symlink output is not allowed")
            path.write_bytes(data)
    return {name: len(data) for name, data in artifacts.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check without writing")
    args = parser.parse_args()
    try:
        print(json.dumps(build(check=args.check), indent=2))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
