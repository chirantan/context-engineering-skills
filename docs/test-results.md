# Test results — 7 December 2026

Status: public development preview for user testing; cross-provider stable-release gate pending. The recorded Claude authentication failure remains unresolved by these historical trials.

## Unified log and wake catch-up contracts

The current deterministic suite passes 50 tests. Five new configuration tests cover a shared log locator for journal/decision/event roles, agent and marker requirements, malformed catch-up configuration, optional saved views, and credential exclusion. Legacy mappings remain supported until an authorized cutover. These tests validate configuration, not remote filtering, scheduler execution or model behavior.

The shared model, save/resume/audit guidance and adapters now describe how the existing work trail carries attention. Published log entries remain immutable; handoff relationships use appended records. The package still has nine skills. The [sync record](notion-sync.md) records the source decisions and explicit exclusions.

The startup text measurement was rerun for the larger instructions, with the [preceding measurement](../evals/results/startup-tokens-before-unified-log.json) preserved. It does not exercise a live unified-log catch-up or establish its token savings. Historical behavioral evidence below remains unchanged and is not a pass claim for this new contract. Live saved-view pagination, marker recovery and cross-runtime routine behavior remain to be tested in a configured store.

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
