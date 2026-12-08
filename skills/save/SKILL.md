---
name: save
description: Preserve useful project reasoning, decisions and artifacts during work or before a handoff, interruption or session close. Classify information into appropriate durable records, reconcile related writes, and leave an exact recovery step when persistence is incomplete. Includes first-use context-store setup.
license: MIT
---

# Save

Make useful work recoverable and findable while preserving the strength and provenance of each claim. Checkpoint before continuity is at risk; session close is reconciliation, not the first save.

## Connect and scope

Use this project's `.context-engineering/config.json`, or the complete configuration supplied in project instructions or their linked configuration record. If missing or invalid, follow [setup](references/setup.md). Read the selected adapter and [record model](references/model.md). If persistence is not authorized, produce a proposed checkpoint without writing. Do not install a new storage system merely to save a short note.

## Decide what deserves a record

Checkpoint when useful evidence, reasoning, a decision, an artifact, a blocker or the next action materially changes, and before compaction or handoff. Skip trivial acknowledgments and discarded alternatives unless they explain a consequential decision.

Route each item to its narrowest durable home:

With a unified log, journal/work, routine, decision, event and achievement records are entries or views in that same trail. Append the entry with relevance tags derived from the Agent Registry; this existing record is also the nudge. Do not create a second event or notification to announce it. Link artifacts in their owning locations. Append checkpoint/correction records with the same session/operation identity instead of rewriting published log entries. Follow the [unified log contract](references/model.md#unified-shared-log) for types, routine runs and routing.

| Information | Home | Preserve |
| --- | --- | --- |
| Unfinished reasoning or a draft | Working checkpoint | Current hypotheses, evidence, uncertainty, exact next step |
| A material event that occurred | Event record | What happened, when known, consequence, sources |
| A choice approved by an authorized person | Decision record | Exact scope, authority evidence, effective status, supersession |
| Reusable domain knowledge or deliverable | Canonical artifact | Facts, interpretation, hypotheses, provenance and revisions |
| Artifact identity and location | Registry | Stable identity, purpose, scope, status, locator |
| Current consequences across work | Derived state summary | Source IDs/revisions incorporated and as-of time |

Approval of wording does not prove publication or effectiveness. An agent's proposal does not become an approved decision through repetition. Do not force unfinished work into a shipped-event record. Search the registry before creating a new canonical artifact; update the existing owner when appropriate.

## Persist a recoverable operation

1. Read the target records and revisions. Describe the intended delta. For related writes, save an operation ID and a checklist of expected records, base revisions/fingerprints and verification criteria in the checkpoint before mutating them. If this first save fails, retain an explicit local recovery payload and stop remote mutations.
2. Check for an existing operation or artifact with the same stable identity. Create only when absence is established for the relevant scope. A timeout after creation is ambiguous: search by operation ID and reconcile before retrying. Do not issue another blind create.
3. Apply authorized changes narrowly. Use conditional writes when supported. Otherwise re-read immediately before writing, compare the affected content, and preserve concurrent changes. A re-read is not a lock: serialize writers through a supported mechanism or pause overlapping edits when races cannot be controlled.
4. Verify each changed record's meaning and relationships, recording completed steps. An artifact and its registry entry are complete only when both agree. A successful write response may establish acceptance; read-back or an authoritative returned representation establishes the saved state. Do not claim cross-record transactional guarantees without backend support.
5. On partial failure, keep the same operation ID, record completed and pending writes, and mark the checkpoint `sync-pending`. Retry only the failed step after reconciling live state. Allow at most one automatic retry for a transient failure; do not retry permission, schema or quota failures without a changed condition. Never roll back valid work by deletion merely to make the status look clean.
6. Regenerate a derived summary only after its sources are verified. Preserve displaced historical information where required by the configured retention policy. Summaries are replaceable views; closed history and original evidence retain their meaning.

Use the [operation record example](references/records.md) when multiple records must agree. Keep sensitive source content in its authorized store; a link can be sufficient for a handoff.

## Close or hand off

Use the [shared handoff contract](references/handoff.md) for a cross-participant transfer. Preserve the exact packet revision and a separate receiver acknowledgement.

Confirm what was saved, what remains pending, and the exact next action, with usable record links. Mark a handoff `handed-off` only when both a named receiver and a receiving record are identified and linked. Record acceptance only when observed. If either is missing, leave an `awaiting-handoff` checkpoint rather than inventing a receiver or closing it as complete.

Close only after required durable records and routes are verified. If access remains unavailable, return the unsaved recovery payload and an honest pending status. Closed records are corrected through an attributed amendment, preserving the original meaning.

## Success test

A fresh agent can reconstruct what changed, why, what is approved, what remains uncertain and how to continue. Repeating the operation must not create duplicates or erase another writer's work.
