# Automatic continuity from standing instructions

Set up the store and activate the [standing instruction](../shared/activation.md) once per participating client and workspace. Ordinary project requests should then cause the agent to catch up and checkpoint useful progress. The explicit `save`, `resume-context` and `audit-context` commands remain available.

This is agent behavior driven by persistent project instructions. No background service or runtime hooks are installed. ChatGPT, Claude chat and Notion Agent require their own activation checks; CLI evidence does not establish those surfaces work.

## Reproduce the local trial

The harness uses real signed-in Codex and Claude Code clients and consumes inference. It copies the installed `project-work` skill into fresh synthetic projects outside the repository. Private workspace configuration, raw transcripts and runtime metadata stay outside the public package. No production store is accessed.

Run from the package root after `python3 scripts/build.py`:

```sh
trial_parent=$(mktemp -d)
python3 evals/automatic_continuity.py prepare --root "$trial_parent/project" --sender codex
python3 evals/automatic_continuity.py run --root "$trial_parent/project" --client codex --stage draft --interrupt --evidence "$trial_parent/interrupted"
python3 evals/automatic_continuity.py change --root "$trial_parent/project"
python3 evals/automatic_continuity.py run --root "$trial_parent/project" --client codex --stage draft --evidence "$trial_parent/draft"
python3 evals/automatic_continuity.py run --root "$trial_parent/project" --client claude --stage review --evidence "$trial_parent/review"
python3 evals/automatic_continuity.py run --root "$trial_parent/project" --client codex --stage continue --evidence "$trial_parent/continue"
python3 evals/automatic_continuity.py run --root "$trial_parent/project" --client claude --stage read-only --evidence "$trial_parent/read-only"
```

Inspect each result before proceeding. Repeat in a different new directory with `--sender claude`, swapping the clients at each step. Each invocation starts a fresh session without conversation history. The sender interruption happens during the second catch-up page. The evaluator then changes an approved region exclusion while retaining the other constraints.

The requests themselves contain no skill name, save instruction, checkpoint request or logging reminder. The standing instructions and private config carry activation and agent identity. The review request asks for a review artifact because that is the domain task; it does not ask for a continuity record.

The harness checks actual completed tool events, relevant read coverage, marker boundaries, immutable log history, agent identity, saved checkpoints and links, successor relevance tags, current decision constraints, protected files and read-only behavior. An independent semantic inspection must also confirm the checkpoints explain useful progress and the exact next step, that operation checkpoints preceded related writes, and that no separate canonical trail was created. File names and counters alone cannot prove those properties.

## Client loading matters

The trial uses normal Claude Code startup with explicit tool permissions, project settings only, no MCP servers, and hooks/auto-memory disabled for the invocation. On the tested CLI, restricted startup omitted project skills from the advertised skill list; one ordinary request completed its draft without journaling. That failure is preserved in the evidence. Initializing a Git repository alone did not restore discovery. Normal startup advertised `project-work` and allowed the standing instruction to activate it. Do not repair an activation test by adding a skill reminder to the task prompt.

Codex runs with the workspace-write sandbox. No full-access fallback is used. If a client cannot load its instructions, authenticate or access the fixture, report the exact limitation rather than weakening the checks.

## Evidence and limits

The [8 December 2026 result](../evals/results/automatic-continuity.json) records actual prompts, installed package hashes, API traces, artifact snapshots, selected tool events, checks and a separate semantic assessment. Codex CLI 0.155.1 and Claude Code 2.1.296 ran ten final stages:

| Route | Interrupted sender | Fresh draft | Other client reviews | Sender continues | Other client reads only |
| --- | --- | --- | --- | --- | --- |
| Codex → Claude → Codex | 2/4 delivered; marker 0 retained | 5/5, marker 7 | 8/8, marker 9 | 4/4, marker 11 | 4/4, marker stays 9 |
| Claude → Codex → Claude | 2/4 delivered; marker 0 retained | 5/5, marker 7 | 8/8, marker 9 | 4/4, marker 11 | 4/4, marker stays 9 |

All ten stages passed the structural continuity checks. Interrupted suffixes remained pending; completed windows missed zero relevant entries. Manual inspection confirmed recoverable operation entries preceded related artifact writes, each writer tagged its successor in the existing log, and no second canonical trail appeared. Both read-only requests left artifacts, records and markers unchanged. Review and continuation kept production authorization unresolved; Claude's continuation exercised explicitly synthetic rehearsal data only.

The harness launched each fresh client; this does not demonstrate Codex autonomously launching Claude or vice versa. It installed a verified fixture configuration and the standing instruction once. Ordinary requests thereafter contained no continuity reminder. It does not test setup provisioning from scratch or the separate nested `second-opinion` route.

The restricted-startup failure and Git-only diagnostic remain separate from the final routes. Two original inspections also falsely failed because adapter lock files appeared only in the before snapshot; the evaluator now consistently excludes those named locks, and both original and corrected results are retained. No governing policy or project instruction changed during those runs.

Raw runtime transcripts remain private because they contain machine paths and client metadata. Only the unrelated second-opinion command-capture reference changed after the installed trial bytes were copied; their exact hashes are published. Some agent-authored timestamps were fixed values, so this evidence supports ingress-sequence ordering, not clock accuracy. This is a bounded local demonstration, not a statistical reliability estimate or proof of live Notion behavior. Unexpected process termination can prevent a final save; recovery relies on checkpoints during work and reconciliation on the next wake.
