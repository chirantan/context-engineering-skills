# Shared handoff contract, version 1

A packet is an immutable boundary between work segments. Any store can represent these fields in a page, record body or JSON sidecar. A receiving record is separate so acknowledgement cannot silently rewrite the sender's evidence. This protocol coordinates agents when they run; it supplies no push notifications, locking or guaranteed delivery.

## Sender packet

Use `schema_version: 1`, `kind: "handoff"` and these fields:

| Field | Required content |
| --- | --- |
| `id`, `project`, `sender`, `created_at` | Stable packet and project identities, sender identity, timezone-aware observation time |
| `goal`, `summary`, `next_action` | Outcome, actual progress, executable next action and its owner |
| `sources` | Array of `{id, locator, revision}` for governing sources and actual artifacts; optional `sha256` for local file bytes |
| `decisions` | Array of `{id, status, scope, text, source_id}`; preserve partially superseded scope, distinguish proposals from approvals |
| `principles` | Array of `{id, version, application}` for principles materially used; retain source definitions for project-specific principles |
| `verification` | Array of `{claim, result, evidence}`; result `pass`, `fail` or `unrun`; use resolvable evidence for a performed check |
| `unknowns`, `pending_operations` | Arrays; explicit empty arrays if none. Pending operations keep their stable operation IDs, completed steps and recovery action |

Use a structured `next_action` with `owner` and `action`. References can be store URLs, record IDs or paths relative to an agreed store root. Do not embed credentials or private transcripts. A packet is not a grant of authority to its receiver.

Before exposing a packet, save and verify the actual artifacts and registry links. Keep the sender journal `awaiting-handoff` while no receiver record exists. If required writes are unverified, use `sync-pending` and identify recovery first. Save new revisions as new packets or explicit versioned records; retain the exact earlier packet for its receipts.

## Receiver record

1. Read the packet and its pinned principle definitions as needed. Independently open its artifact and governing sources. Confirm identity, current revisions, effective scope and access. A source change may require refreshing the action, not abandoning all prior work.
2. Check the consequential completion claim with the actual evidence; rerun a relevant check when available and authorized. Before reporting or acting on a missing-evidence or mismatch finding, re-open its exact source and reproduce the discrepancy. Bind the observation to its locator, revision/hash and checked field or excerpt; do not confuse neighboring responses. A file hash detects changed bytes, not correctness or source authority.
3. Save a separate receipt with `schema_version: 1`, `kind: "receipt"`, `id`, `project`, `receiver`, `received_at`, `handoff_id`, `handoff_sha256`, `acceptance`, `source_checks`, `verification`, `next_action` and `blockers`. For JSON, fingerprint the exact packet file bytes. For a page representation, retain an immutable JSON export as the fingerprinted packet or use the store's immutable revision plus its equivalent digest.
4. Each `source_checks` entry has `id`, `observed_revision`, `state` (`current`, `refreshed`, `unavailable`) and `resolution`. A changed revision uses `refreshed` and describes its impact. An unavailable source has an explicit blocker. Check every source in the packet, then any newly governing source discovered during refresh. These checks record intake observations: `current` means the pinned revision is unchanged, not that its conclusions still fit changed dependencies. Record any ensuing correction and new revision in verification evidence or the next packet.
5. Use `acceptance: accepted` only when the stated next step is ready. `partial` means useful work can proceed with named limitations; `blocked` means its next action depends on resolution. Preserve pending operation recovery without reissuing an ambiguous write.
6. Link the receipt and named receiver from the sender checkpoint with a narrow, verified update. In a unified append-only log, append a relationship/checkpoint entry referencing the sender packet and receipt instead of editing the sender's entry; the derived checkpoint can now be `handed-off`. For a legacy mutable checkpoint, update its backlink within the existing ownership rules. Acceptance remains the receipt's explicit state. Failed relationship persistence stays pending. A receiver's record establishes receipt, not completion of the whole project.

Receiver verification uses the same claim/result/evidence structure as the packet. `next_action` has `owner` and `action`. Never manufacture a conversation URL; a stable receipt or journal ID is enough. An unreadable packet, missing principle version or conflicting authority produces a precise partial/blocked receipt where authorized, not a fictional acknowledgement.

## Optional local checks

`python3 scripts/handoff.py check packet.json` checks structure. Add `--receipt receipt.json` to check packet identity, exact digest, source coverage and acknowledgement consistency. Add `--root ./context` to compare each packet source's optional SHA-256 with a file under that root. The helper is read-only and performs no remote requests. Paths must stay inside the selected root, without symlink components.

A hash mismatch is expected when a governing source changes; investigate and record refresh in the receipt. The source-byte check intentionally fails rather than declaring the old packet current. Receipt structure can then pass separately after the receiver records how the change affects the work. Schema checks cannot prove truth, approval, actual execution or semantic compatibility. Those require the evidence and independent review above.
