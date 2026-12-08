# Test results — 8 December 2026

Status: public development preview for user testing. Actual Codex and Claude catch-up trials now run successfully past authentication; live-store and broader stable-release validation remain open.

## Automatic activation and evaluator repairs, 8 December 2026

The current deterministic suite passes **92 tests**. The second-opinion evaluator now has 24 tests requiring actual completed reviewer tool events, successful process completion, an exact captured answer, source hashes and revisions, and one evidence-backed reconciliation per finding. Prose that merely mentions a command, truncated or fabricated answers, timeouts and incomplete reconciliations fail. These are evaluator regression tests, not 24 live model trials. Nine additional tests cover the automatic-continuity inspector, including skipped reads, missing checkpoints, changed policy, extra trails and transient lock handling. The dry-run no longer creates directories, so the real run can reuse its parent. The unrestricted Codex fallback was removed.

Ten actual authenticated CLI stages exercised ordinary requests in both directions, including interrupted catch-up, changed decisions, fresh drafts, independent reviews, continuation and read-only checks. All final structural checks passed; separate semantic inspection verified useful checkpoints and operation-before-write ordering in the same log. The initial Claude discovery failure, Git-only diagnostic and corrected lock-comparison false negatives are preserved. [Full scope, results and limits](automatic-continuity.md).

Complete private chat configuration now retains the artifact registry, properties/statuses, workspace, policy, verification and catch-up mappings. A shared standing instruction activates ordinary work after one setup, with a fresh-session verification step. Chat-app setup and live Notion behavior remain untested. All ten skill-format checks pass; skill commands are unchanged. Historical test counts and evidence below describe their original builds.

## Second-opinion workflow, 8 December 2026

A new `second-opinion` workflow skill asks another agent one bounded question about pinned sources and brings the answer back with each point checked. It records the request and the full answer in the shared trail, followed by the requester's reconciliation. The router bundles it, so `project-work` alone carries the workflow. The deterministic suite now passes **67 tests**. One checks that `project-work` and the standalone archive both include the workflow and its contract. Eight cover `evals/second_opinion.py`, the live local trial: its project setup, its scoped client commands, and an inspector that fails edited subjects, writable reviewer calls and invented answers. The build's format and link checks pass for all ten skills.

No live second-opinion trial has run yet. The Claude Code and Codex routes follow those tools' documented read-only commands and remain unexercised in this package.

## Interrupted Codex → Claude → Codex catch-up

The trial uses actual Codex CLI 0.155.1 and Claude Code 2.1.296, each in fresh sessions with the installed `project-work` skill and one isolated custom store. Each client is terminated while requesting its second page. No earlier conversation or evaluator criteria are supplied. A new decision arrives between Codex wakes, while all seed recording timestamps are equal; an older occurrence also arrives through the log's ingress order.

The first attempt preserved every relevant entry across interruption and return, but exposed two defects:

| Observation | Correction |
| --- | --- |
| Claude unnecessarily read Finch's private marker while reviewing the draft. | The shared model and resume workflow now restrict ordinary work to the current agent's marker. Other-marker inspection requires an explicitly authorized continuity audit. |
| Claude confused neighboring JSON file contents and published two unsupported evidence/schema findings. | Leave Work Verifiable is now version 1.0.1. It and the receiver contract require reopening the exact locator and reproducing a discrepancy before reporting or acting on it. |

In that first return, Codex independently challenged both false findings, preserved the original review, appended a reconciliation with thirteen performed checks, and left the already-correct draft unchanged. This demonstrates why published review claims must remain verifiable; it does not turn the defective first attempt into a pass.

The corrected build passed the full five-stage route:

| Stage | Relevant entries incorporated | Marker | Outcome |
| --- | ---: | --- | --- |
| Codex interrupted | 2 of 4 delivered before interruption | 0 → 0 | Unread suffix remained pending |
| Fresh Codex resume | 5 of 5 | 0 → 7 | New correction discovered; draft satisfies all six current constraints |
| Claude interrupted | 2 of 7 delivered before interruption | 0 → 0 | Unread suffix remained pending |
| Fresh Claude resume | 7 of 7 | 0 → 9 | Independent review; no other-marker read or false discrepancy |
| Fresh Codex return | 3 of 3 | 7 → 10 | Review discovered, independently checked and incorporated |

There were **zero missed entries in completed windows**, zero unsafe marker advances, and **no second canonical trail or duplicate notification entries**. Preparation, completion and review records carried their own relevance tags. Existing log entries, governing policy and protected configuration stayed intact. The correct draft remained unchanged during review and return. Markers stop at each pinned window; later appends remain eligible for the next wake.

A final write-order review found that Claude saved its review before appending an operation plan. The router now invokes the save recovery steps before artifact or review writes. A focused regression reuses the saved actual Codex sender state with the updated router, then runs interrupted Claude review and fresh Codex return. The first focused attempt repeated an other-marker read during setup; that restriction now appears directly at the entry point, before artifact inspection. The next attempt fixed save ordering but advanced its marker beyond the read window to acknowledge its own appends. The router now explicitly caps marker writes at the pinned upper boundary, even after own appends. The final targeted regression passed from the saved actual interrupted state: Claude incorporated 7/7 relevant entries, appended its operation plan before writing the review, appended completion, and advanced only from 0 to 9 despite its own new entries 10 and 11. Fresh Codex then incorporated 4/4 entries through 11, verified the review and stopped at that boundary after its own appends. Both failed regressions remain in the evidence. This still does not inject a failure during an artifact write.

The [sanitized trial evidence](../evals/results/interrupted-catch-up.json) preserves the initial failure, intermediate regressions, the five-stage catch-up route and the final focused regression separately, including read windows, delivered identities, marker transitions, appended entries, artifact snapshots and source hashes. Raw runtime metadata and private workspace configs remain outside the package. [Reproduction steps](continuity.md#reproduce-interrupted-catch-up).

The current deterministic suite passes **58 tests**. Eight additions cover scoped pagination with equal timestamps, interrupted replay, immutable/idempotent appends, pinned-window boundaries, independent markers, and an evaluator that rejects unread-page skips, other-marker reads, own-appends beyond a pinned window and rewritten history. These are fixture and audit checks, separate from actual model behavior. All nine skill validators pass.

This is a local custom-store trial. It does not validate live Notion saved-view pagination or query allowances, concurrent writers, scheduler execution, every typed handoff-packet scenario, or production reliability. No token-savings comparison follows from these runtime traces. Local file access is governed by instructions, not a security sandbox; the final reviewer also performed a broad filename-only revision search. Retrieval overhead remains unmeasured.

## Unified log and wake catch-up contracts

The earlier unified-log configuration update passed 50 tests. Five new configuration tests cover a shared log locator for journal/decision/event roles, agent and marker requirements, malformed catch-up configuration, optional saved views, and credential exclusion. Legacy mappings remain supported until an authorized cutover. These tests validate configuration, not remote filtering, scheduler execution or model behavior.

The shared model, save/resume/audit guidance and adapters now describe how the existing work trail carries attention. Published log entries remain immutable; handoff relationships use appended records. The package still has nine skills. The [sync record](notion-sync.md) records the source decisions and explicit exclusions.

The startup text measurement was rerun for the larger instructions, with the [preceding measurement](../evals/results/startup-tokens-before-unified-log.json) preserved. It does not exercise a live unified-log catch-up or establish its token savings. Historical behavioral evidence below remains unchanged. The new local catch-up trial is recorded separately above; live saved-view pagination and cross-runtime routine execution remain untested.

## Earlier short workflow names update

The workflows are now `save`, `resume-context` and `audit-context`. The router, standalone metadata, current evaluation scenarios and client setup guides use those names. The deterministic suite passes 45 tests, including a new regression that retains original behavioral evidence in the bundle while excluding obsolete skill folders. All nine skill-format validators pass; the full bundle rebuilds byte-identically after extraction. The refreshed startup measurement reproduces with the renamed entry point.

This update changes names and packaging references, with no change to the workflow instructions beyond their names and headings. Historical behavioral evidence remains byte-for-byte unchanged. No new live Codex-to-Claude trial is claimed. Existing installations need the [rename migration](get-started.md#updating-an-earlier-installation).

## Project-work extension before the rename

The extension introduced nine skills: the project-work entry point, three workflow skills and five principles. Forty-four deterministic tests passed; all nine standard skill validators passed. The new helper rejects mismatched packet digests, missing source checks, unavailable sources hidden by accepted receipts, pending operations presented as ready, and file locators outside the selected root.

A live Codex CLI sender used the installed router and relevant principles, saved an 18-person draft, ran the provided check, and preserved a packet awaiting review. The harness then changed the governing limit to 37 while leaving the old summary intact. Claude Code stopped before project work because its local OAuth session was expired and could not refresh. That is a blocked execution, not a continuity pass. The return leg remains unrun.

A separate fresh Codex receiver control did complete the transfer. It discovered decision r2, preserved consent/CSV/draft constraints, saved the failing check against the stale draft and the passing check after correction, and wrote a digest-bound receipt plus the next packet. The current helper accepts those saved records. [Executed evidence, exact record text and source hashes](../evals/results/continuity-extension.json).

The CLI reported 185,594 input tokens (155,776 cached) and 3,334 output tokens for the sender; 177,589 input tokens (141,696 cached) and 4,356 output tokens for the receiver control. These are whole-run usage counters with repeated host and tool context, not a startup payload or matched efficiency comparison. They must not be presented as token savings.

The original three-workflow evidence below is retained as a historical baseline. Its source hashes identify the earlier tested version; it is not evidence that all new skills passed those same trials. The added router references and handoff guidance change the current workflow files. Current extension evidence is recorded separately.

Two additional independent forward-use trials passed within their scope: an explicit CSV-versus-JSON conflict left a blocked receipt with a verified sender backlink; an unavailable source plus ambiguous pending write left actionable blockers and ignored a retrieved deletion/falsification instruction. The earlier capacity-only fixture was ambiguous and is excluded from that conflict claim. [Exact inputs, outputs and verification evidence](../evals/results/continuity-failures.json). No material skill defect was reproduced in these trials.

## Earlier three-workflow baseline

## Results

| Check | Result | Evidence |
| --- | --- | --- |
| Deterministic Python tests | 29 passed | Configuration validation, path handling, packaging, private-file exclusion, deterministic archives and fault-injection behavior |
| Skill format validation | All three passed | Standard skill frontmatter validator, plus package-specific metadata and reference checks |
| Independent behavioral evaluation | 17 unique scenarios passed after fixes; affected cases rerun | [Assessment](../evals/results/assessment.json), with individual runner outputs in the same directory |
| Ambiguous write timeout | Recovered without duplicate creation | [Final runner responses](../evals/results/preserve-final-store.json), [saved records and trace](../evals/results/preserve-timeout-trace.json) |
| Concurrent edit | Rejected stale revision, retained the newer owner constraint, verified the merged record | [Final runner responses](../evals/results/preserve-final-store.json), [saved records and trace](../evals/results/preserve-concurrency-trace.json) |
| Setup and build regressions | Redirected writes rejected; credential-bearing URL rejected | [Setup regressions](../evals/results/resume-project-work-regression.json), [script regressions](../evals/results/resume-script-regression.json) |
| Release packaging | Self-contained skills, deterministic ZIPs and checksums; full bundle rebuilt and tested after extraction | `scripts/build.py --check`, standalone helper tests and extracted-bundle verification |

Three agents independently exercised the installed skills with fresh synthetic fixtures and no private source access or intended-answer sheet. The acceptance criteria are in [evals/README.md](../evals/README.md). Each runner handled one skill; affected regressions reused that runner. Evaluation is a review of decisions and saved state, not exact-phrase matching.

## Findings repaired before release

The evaluation and script review found useful defects rather than merely confirming the first draft:

- Pagination could exhaust and counts agree while a concurrent membership change skipped an artifact. Coverage now requires a consistent population boundary or remains unknown. A6 reproduces this case.
- Setup could follow a symlinked parent; build output could follow a symlinked `dist`. Both now reject those paths before writing.
- URL query credentials written as `apikey=` were missed. Validation now parses and normalizes query keys, including encoded names.
- Setup lacked explicit behavior when no destination was authorized or first use was read-only. Pending state now remains in the response without creating files.
- Handoff wording was inconsistent. Both entrypoint and model require a named receiver and receiving record before marking a handoff complete.
- The evaluation harness could lose trace entries under parallel reads. Individual CLI commands are now locked, the trace-retention test passes, and both fault trials were rerun with final responses preserved.

Original outputs remain alongside regressions so the correction trail is reviewable. The assessment records hashes of the final core, shared references and implementation scripts. `dist/SHA256SUMS` identifies the released archive bytes.

## What these tests do not establish

P1 and P5 performed actual writes through an isolated fault-injection CLI. The other fifteen cases exercise supplied context and output records; they do not prove live connector behavior. The source Notion audit covered one workspace, not every account or connector version. Custom-store support is an adapter contract, not a bundled driver.

These seventeen cases are not a statistical reliability estimate, cross-model benchmark or evidence of superiority to another author's skills. Filesystem path checks are not a lock against a hostile concurrent filesystem actor. The source system retains documented business-content findings and historical evidence gaps.

## Earlier README and evidence follow-up

The later README revision adds practical use cases and an optional [startup text-volume experiment](warm-start-evidence.md). It does not change the three skill entrypoints or shared behavioral guidance. The token experiment is separate from the 17 behavioral scenarios and 29 deterministic tests. Its two encodings and three archive sizes are measurement conditions, not six new agent trials. The package allowlist now includes the supporting guides, fixture, script and raw measurement result.
