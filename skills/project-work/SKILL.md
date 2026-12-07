---
name: project-work
description: Start, continue, review or hand off ongoing project work across agents and tools. Establish the shared context store, resume from current sources, apply relevant operating principles, and preserve verifiable progress. Use for substantive project work; skip one-off questions with no project continuity need.
license: MIT
---

# Project work

Make each work segment useful to the next participant. This entry point coordinates a working loop; it grants no additional permission and does not install a background service.

## Enter once per work segment

1. Identify the project and the user's current outcome. Locate its `.context-engineering/config.json` or explicitly supplied configuration. Reuse an existing store choice. If setup is needed, follow [setup](references/setup.md); ask only for a missing store or destination choice.
2. Follow [resume](references/workflows/resume-project-work.md) to assemble current context. A handoff is a starting map: refresh governing sources and verify its artifact before depending on it. If receiving a packet, follow the [handoff contract](references/handoff.md).
3. Read the compact [principle routing table](references/principles.md). Load the relevant leaf when its trigger appears. Honor all applicable binding constraints even if no leaf needs opening. Record the principle IDs and versions that materially governed this segment, plus any project-specific principles from their owning source.
4. State the next useful action and material blockers briefly. Proceed within the user's authorized scope. Do not turn routine work into a ceremony or require approval for already authorized actions.

## Work and checkpoint

Perform the requested domain work with the appropriate tools or domain skills. This skill does not replace engineering, research, writing or review expertise.

- Refresh a governing source when another writer changed it, a material conflict appears, or the next consequential action depends on its currency.
- Use [preserve](references/workflows/preserve-project-knowledge.md) after material progress and before interruption, compaction or transfer. Keep the operation recoverable if persistence fails.
- Use [audit](references/workflows/audit-context-integrity.md) when context integrity is in question or a health check is requested. A routine work segment does not require a full workspace audit.
- Follow [surface conflicts](references/principles/principle-surface-conflicts.md) for unresolved authority or overlapping edits; continue unaffected work.

Load only the workflow section and source evidence needed. A routing table is an index, not an instruction to read every file at startup. The bundled workflows and principles make this entry point usable without companion skill installations.

## Leave a useful boundary

Save the actual deliverable, verification evidence, governing decisions, material uncertainty and exact next action. For cross-participant transfer, prepare a packet under the [handoff contract](references/handoff.md). Identify the receiving record only when it exists. An offline destination remains `awaiting-handoff`; a receiver can record blocked or partial acceptance without pretending it is ready.

End with a concise account of what changed, what was verified, what remains pending and where the successor starts. A read-only session returns a proposed record without writing it.

## Success test

A fresh participant can find the current artifact, determine which decisions still govern it, check the claimed result and take the next authorized step. If a necessary dependency is missing, that participant can identify the exact gap instead of guessing.
