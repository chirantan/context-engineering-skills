---
name: resume-context
description: Reconstruct a compact, trustworthy working context when starting or resuming project work across conversations, people, or tools. Locate current decisions, unfinished work and canonical artifacts, identify stale or conflicting state, and produce an executable next step. Includes first-use context-store setup.
license: MIT
---

# Resume context

Enable useful work without making the user retell the project. Completion means the next action is grounded in current sources, with remaining uncertainty visible.

## Connect once

Find the project's `.context-engineering/config.json`, or use the complete configuration supplied in project instructions or their linked configuration record. Do not borrow another project's configuration. If absent, incomplete, or pointing at a different workspace, follow [setup](references/setup.md). Respect a store choice already supplied. Read only the chosen adapter and the needed parts of the [record model](references/model.md).

## Assemble the working brief

When a unified log is configured, first catch up on wake: read one saved filtered view or equivalent query for entries since this agent's last-read marker whose relevance tags include its declared name. Read that slice, not other agents' trails. Follow the [marker and coverage rules](references/model.md#catch-up-and-last-read-markers); verify workspace, agent and log identity, retain timestamp ties/partial batches, and advance only after incorporation and required persistence. A missing marker needs an explicit bootstrap boundary. Read-only mode proposes a marker without writing. An unavailable or capped read is partial catch-up, not “nothing new.” Relevant entries route the following checks; avoid fetching the same journal/decision history again.

Use only your own marker during ordinary work. Review another agent's artifact and published evidence without reading its private cursor. A separate, explicitly authorized continuity audit may inspect other markers when needed.

1. Establish the user's current goal and project. A current explicit request can change earlier priorities; do not silently absorb unrelated work. Retrieve an answerable fact before asking for it. Ask only for an unresolved choice that materially changes the work.
2. Read the compact health record, if configured. Check its scope, age and coverage. An absent health record means unknown health, not a failure of every source. A critical unresolved conflict blocks the affected action; independent work may continue.
3. Retrieve the relevant project/task state, active and partially superseded decisions, and the most recent matching unfinished checkpoint. Inspect the remaining scope of partially superseded decisions. Do not choose a checkpoint by timestamp alone: match project, goal and successor links. A closed checkpoint is history, not an instruction to reopen work.
4. Locate the artifact through the registry. Fetch a small candidate set, choose the source that owns the question, and inspect its contents and omission metadata. A missing result from search or a capped query does not prove that the artifact does not exist. Narrow or use complete scoped enumeration before creating a replacement.
5. Reconcile summary claims with authoritative records. Check incorporated source IDs/revisions, not just modification dates. Keep observed facts, interpretations, hypotheses and approved decisions distinguishable. Use memory as a locator, not evidence that a choice remains current.
6. Resolve an apparent conflict through scope, explicit authority and supersession evidence. Newer text alone does not win. If two binding sources remain incompatible, show the precise conflict and pause dependent work. Do not silently drop a binding constraint to meet a retrieval budget.

Prefer links and a small set of necessary excerpts. Expand retrieval only for a material gap, conflicting claim or missing dependency. Stop once the next action can be performed reliably; do not load an entire archive for reassurance.

For a cross-participant handoff, follow the [handoff contract](references/handoff.md): verify the packet against current sources and record receipt only when observed.

## Return and continue

Give a concise working brief containing:

- Goal and current project.
- Decisions and constraints that govern this action, with sources.
- Current artifact, unfinished work and what is verified.
- Material unknowns, conflicts or unavailable sources.
- Next executable step and who owns it.

When continuation is authorized, proceed with that step. A read-only resume does not create journals, alter priorities or repair records. For an authorized working session, maintain a checkpoint using the record model; the companion preservation skill is convenient but not required.

If the store is unavailable, use only explicitly available local evidence, label its freshness, and give the missing-source requirement. Do not invent current state or ask the user to replay facts you can still retrieve.

## Success test

An unfamiliar agent can identify the governing decision and take the stated next step without replaying the old conversation. If a necessary source or authority is unresolved, report a partial resume with the exact dependency instead of claiming readiness.
