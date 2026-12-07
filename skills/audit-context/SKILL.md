---
name: audit-context
description: Audit a project's context store for stale state, contradictory authority, missing or duplicate canonical routes, incomplete handoffs and unverified writes. Report coverage separately from severity and perform only authorized repairs. Use for explicit context health checks or observed continuity failures. Includes first-use context-store setup.
license: MIT
---

# Audit context

Determine whether the context needed for a defined task can be trusted. Test declared invariants against observed state; record what could not be checked. Audit health is a conclusion supported by evidence, not a completion label.

## Establish the audit

Use this project's config, or follow [setup](references/setup.md) if it is absent or invalid. Read the selected adapter and [record model](references/model.md). Name the audit scope, population, relevant time interval, as-of time and permitted mode. Default an audit-only request to read-only. Existing write credentials or a config mode do not override the request.

Choose checks appropriate to the system. Unconfigured optional roles are not failures; record them as not applicable with a reason. Missing required evidence is unknown. Use [record examples](references/records.md) for the report.

## Check the invariants

| Check | Evidence needed |
| --- | --- |
| Routes and visibility | Required locators resolve in the intended workspace; results are not truncated or omitted |
| Source authority | Applicable instructions and active decisions have compatible scope and explicit supersession; timestamps alone do not decide |
| Canonical ownership | Each artifact in the declared population has a current route; each route points to the intended artifact; duplicate ownership is investigated |
| Working continuity | Unfinished records have a goal, current evidence, usable source links and an exact next step; a claimed handoff has a real receiver |
| Wake catch-up | One configured log, purpose-based relevance tags, immutable writer-owned entries, and markers that do not skip unread or partially fetched entries; work records themselves carry attention without duplicate notification trails |
| Decision preservation | Relevant approved decisions are represented with authority evidence and correct status |
| Derived state | Summaries incorporate the relevant source changes and identify their source revisions/as-of boundary |
| Write completion | Multi-record operations are verified or visibly pending; retries have not created duplicate identities |
| Retrieval budget | Routine startup avoids growing history and retains all applicable binding constraints |

Enumerate the complete declared population for absence or uniqueness claims. Follow pagination and preserve filters; deduplicate stable IDs when combining partitions. Record counts and any cap. If tools cannot enumerate it, narrow the claim or mark that check unknown. Sampling is useful for content quality; it cannot prove completeness.

Establish a consistent population boundary: a read snapshot/version, a verified quiescent window, or documented pagination semantics plus reconciliation of the full stable-ID/revision set. Concurrent additions, removals or status changes can skip records even when cursors end and counts match. If membership changes, retry enumeration once after it stabilizes; if consistency cannot be established, mark membership coverage unknown. A second count alone is insufficient. Without snapshot isolation, report the observed interval and consistency evidence rather than claiming an exact point-in-time snapshot.

Classify each check `pass`, `fail`, `unknown` or `not-applicable`. Separately classify the impact of a failure: critical (blocks reliance on affected context), warning (work can continue with a named limitation), or information. A reachable page can still be wrong. A current timestamp can still hide an omitted event.

## Diagnose and repair within authority

A finding states the invariant, expected and observed state, source evidence, impact, likely cause, proposed correction and verification condition. Distinguish an observed defect from a suspected cause.

For authorized safe repairs, use the preservation procedure: durable operation ID, base revision, narrow change, verification and pending recovery. This skill is self-contained: those mechanics are in the [record model](references/model.md). Factual link repair requires a verified target. Changing priority, meaning, canonical ownership or an approved decision requires the appropriate authority. Never delete or merge merely because two titles resemble each other.

After repair, re-run the failed check and affected dependencies. Mark repaired only when verification succeeds. Repeated failures warrant a proposed process correction supported by recurrence evidence, not an accumulating list of universal bans.

## Report health honestly

Return scope and as-of time, coverage, findings ranked by impact, verified repairs, unknown checks and next actions. Keep the health record compact and link the detailed report.

- **Green:** all required checks passed with complete declared coverage; no unresolved critical or warning failures.
- **Amber:** required coverage is incomplete, a required check is unknown, or a recoverable warning remains.
- **Red:** an unresolved critical failure prevents safe reliance on affected context. Name the affected scope; other work need not stop.

Do not upgrade health after an attempted repair, a partial read or an unavailable query. Update `last_full_audit` only when every required check has completed; keep `last_check` separate. A complete audit may still be Red. An incomplete audit cannot be Green.

## Success test

Another person can trace every finding and health conclusion to observed evidence, see the audit's limits, and repeat the checks. No unapproved mutation occurs during a read-only audit.
