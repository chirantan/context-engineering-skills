# Develop and verify Continuity Skills

Run from the package root with Python 3.10+:

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests -v
python3 scripts/build.py --check
```

Edit shared references in `shared/` and the helper in `scripts/configure.py`. The build copies them into each skill so standalone installation works, validates skill links and metadata, excludes private files, and produces deterministic ZIPs with SHA-256 checksums. Do not edit generated copies.

The build produces `dist/continuity-skills.zip`, nine individual skill archives and `dist/SHA256SUMS`. The combined archive contains the full public source package. Individual archives retain their skill names, such as `save.zip`, `resume-context.zip` and `audit-context.zip`. When rebuilding an older checkout, discard the obsolete combined archive from `dist/`; the build does not remove existing files.

Public package files are explicitly allowlisted in `scripts/build.py`. Add new supporting docs or evaluation artifacts there when they belong in the release. Never add private configuration or source workspace evidence. The full bundle includes the sources needed to rebuild it.

Behavioral evaluation prompts and acceptance criteria live in [evals/](../evals/README.md). Run agents with only the installed skill and a fresh fixture, with no access to the private source workspace or intended answers. Preserve their outputs and tool traces. See [quality criteria](quality.md) and [test results](test-results.md).

The optional [startup token experiment](warm-start-evidence.md) has its own pinned tokenizer dependency. It measures text volume and is separate from the behavioral test count. The core skills and regular test suite do not need that dependency.

## Project-work extension

Build all nine skill folders with `python3 scripts/build.py`. The router bundles workflow bodies and principle definitions from their owning skill sources. Edit those sources, then regenerate. Leaf principle skills contain no setup machinery. `scripts/handoff.py` provides optional read-only validation; its unit tests exercise digest identity, current revisions, unavailable sources, pending operations and path boundaries.

`evals/continuity.py` prepares a synthetic project and runs authenticated local clients with captured process and file evidence. It consumes inference. Review the prompts and commands before running. Keep raw client traces private; they can contain runtime metadata or local paths even when project content is synthetic. Public evidence must be explicitly selected and sanitized.

## Design inspiration

The wrapper-and-principles composition was inspired by [pstack](https://github.com/ahmedbenaw/pstack). These instructions were independently written from the source system and its observed gaps. No pstack code or instruction body is included.

## Repository checks

The [GitHub Actions template](ci/validate.yml) runs the deterministic suite and package build on Linux and macOS, and checks that regenerated skill files match committed versions. It is not active: the publication token lacks GitHub workflow-write permission. When that permission is available, copy it to `.github/workflows/validate.yml` and commit it. The template performs no authenticated agent runs or remote context-store operations. User testing follows [the first-run guide](try-it.md); full cross-provider validation remains a separate release criterion.
