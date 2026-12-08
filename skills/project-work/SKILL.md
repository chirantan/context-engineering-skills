---
name: project-work
description: Start, continue, review or hand off ongoing project work across agents and tools. Establish the shared context store, resume from current sources, apply relevant operating principles, and preserve verifiable progress. Use for substantive project work; skip one-off questions with no project continuity need.
license: MIT
---

# Project work

Make each work segment useful to the next participant. This entry point coordinates a working loop; it grants no additional permission and does not install a background service.

## Enter once per work segment

1. Identify the project and the user's current outcome. Locate its `.context-engineering/config.json` or explicitly supplied configuration. Reuse an existing store choice. If setup is needed, follow [setup](references/setup.md); ask only for a missing store or destination choice.
2. Resolve and read only this agent's configured catch-up marker; setup checks and artifact reviews do not require other agents' marker values. Follow [resume-context](references/workflows/resume-context.md) before inspecting project artifacts, so relevant entries route the work. A pinned read boundary is the maximum marker for this wake: never advance past it, even to acknowledge your own later appends. Those entries wait for the next wake. A handoff is a starting map: refresh governing sources and verify its artifact before depending on it. If receiving a packet, follow the [handoff contract](references/handoff.md).
3. Read the compact [principle routing table](references/principles.md). Load the relevant leaf when its trigger appears. Honor all applicable binding constraints even if no leaf needs opening. Record the principle IDs and versions that materially governed this segment, plus any project-specific principles from their owning source.
4. State the next useful action and material blockers briefly. Proceed within the user's authorized scope. Do not turn routine work into a ceremony or require approval for already authorized actions.

## Work and checkpoint

Once activated by project instructions, perform this loop without waiting for a skill command or a reminder to save. Checkpoint material decisions and research findings as well as file changes. Before the final response, verify that the latest useful progress is covered by a durable checkpoint; if persistence is unavailable, state what remains pending and retain its recovery payload. Read-only requests still produce proposals without writes.

Perform the requested domain work with the appropriate tools or domain skills. This skill does not replace engineering, research, writing or review expertise.

- Refresh a governing source when another writer changed it, a material conflict appears, or the next consequential action depends on its currency.
- Before writing related artifacts or review evidence, follow the recoverable-operation steps in [save](references/workflows/save.md): persist the operation plan first. In a unified log, that plan and its later outcome are linked work entries in the same trail. Do not postpone the first checkpoint until after the artifact write.
- Use [save](references/workflows/save.md) after material progress and before interruption, compaction or transfer. Keep the operation recoverable if persistence fails.
- Use [audit-context](references/workflows/audit-context.md) when context integrity is in question or a health check is requested. A routine work segment does not require a full workspace audit.
- Use [second-opinion](references/workflows/second-opinion.md) when the user asks for another agent's view or an independent check before a consequential step. One request and one answer; the opinion informs the owner and approves nothing.
- Follow [surface conflicts](references/principles/principle-surface-conflicts.md) for unresolved authority or overlapping edits; continue unaffected work.

Load only the workflow section and source evidence needed. A routing table is an index, not an instruction to read every file at startup. The bundled workflows and principles make this entry point usable without companion skill installations.

## Leave a useful boundary

Save the actual deliverable, verification evidence, governing decisions, material uncertainty and exact next action. For cross-participant transfer, prepare a packet under the [handoff contract](references/handoff.md). Identify the receiving record only when it exists. An offline destination remains `awaiting-handoff`; a receiver can record blocked or partial acceptance without pretending it is ready.

End with a concise account of what changed, what was verified, what remains pending and where the successor starts. A read-only session returns a proposed record without writing it.

## Success test

A fresh participant can find the current artifact, determine which decisions still govern it, check the claimed result and take the next authorized step. If a necessary dependency is missing, that participant can identify the exact gap instead of guessing.
