# Compact record examples

Synthetic examples. Adapt field names to the selected store.

## One work record also directs attention

```json
{
  "id": "entry-17",
  "who": "Finch",
  "what": "Prepared a migration draft for review",
  "link": "artifacts/migration-draft.md",
  "when": "2026-01-15T10:00:00Z",
  "type": "work",
  "relevance_tags": ["Pebble"],
  "session": "session-42",
  "status": "awaiting-handoff"
}
```

Finch and Pebble are fictional names. Pebble's registry purpose is reviewing migration plans. This is the work checkpoint and the directed nudge; no second event entry announces it. Pebble reads it on wake and independently checks the draft before recording a receipt. Tagging Pebble does not assign the work or prove acceptance. A later correction appends a new entry linked to `entry-17`.

## Portable routine definition

```json
{
  "name": "Review changed migration drafts",
  "version": 1,
  "trigger": {"kind": "schedule", "expression": "0 9 * * 1-5", "timezone": "UTC"},
  "instructions": "Read tagged entries since the private marker, review changed drafts, and record unresolved checks.",
  "owner_agent": "Pebble",
  "expected_output": "A review linked to the draft, with checks and next action",
  "log_to": "log"
}
```

The trigger expression in this example uses cron syntax. A scheduler must support or translate its semantics and timezone. Log each run as `routine` with its run identity, definition version, actual result and evidence; a missed or failed run is not an achievement. This definition installs nothing.

## Checkpoint

```json
{
  "id": "session-42",
  "project": "harbor",
  "goal": "Prepare a reviewed migration plan",
  "status": "sync-pending",
  "summary": "The plan draft is saved; its registry route is still unverified.",
  "evidence": ["interview-7#constraints"],
  "hypotheses": ["A phased migration may reduce support load; untested."],
  "decisions": ["decision-4"],
  "open_questions": ["Who will run the first rehearsal?"],
  "next_step": "Look up operation op-42 and verify the existing registry entry before retrying.",
  "operation": {
    "id": "op-42",
    "steps": [
      {"record": "plan-8", "base_revision": "r2", "state": "verified", "saved_revision": "r3"},
      {"record": "route-plan-8", "state": "unknown-after-timeout"}
    ]
  }
}
```

## Audit report

```json
{
  "scope": "Harbor migration context, registered current artifacts",
  "as_of": "2026-01-15T10:00:00Z",
  "coverage": {"expected": 12, "inspected": 10, "pagination_complete": false},
  "checks": [
    {"id": "routes", "result": "unknown", "evidence": "Page 2 unavailable; 10 inspected routes resolve."},
    {"id": "handoff", "result": "fail", "impact": "warning", "evidence": "session-41 lacks a receiving record."}
  ],
  "health": "amber",
  "last_check": "2026-01-15T10:00:00Z",
  "last_full_audit": "2026-01-08T10:00:00Z",
  "next_action": "Restore enumeration access, then inspect the remaining two routes."
}
```

The report does not call the ten inspected routes a complete pass. A finished report and a complete audit are separate facts.
