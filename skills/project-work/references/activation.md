# Activate continuity once

Use this instruction in the project's `AGENTS.md`, or the client's persistent project instructions. For Claude Code, import the same `AGENTS.md` from `CLAUDE.md` with `@AGENTS.md`. Preserve existing project rules. Supply the private configuration location and this client's declared agent name alongside the instruction; do not copy private settings into a public repository.

```text
For substantive work in this configured workspace, automatically follow project-work.
Use this workspace's continuity configuration and your declared agent identity.
Catch up before acting. Record recoverable operations before related writes, and
checkpoint material progress, decisions, findings and blockers as you work.
Before finishing, verify that the existing shared trail covers the useful outcome,
what was checked and the exact next step. Do not wait for a skill or save command.
Use the existing trail; do not add a separate notification history. If persistence
fails, retain the recovery payload and report the pending state. Respect read-only
requests and the current task's authorization. One-off questions need no ceremony.
```

For file-based clients the configuration normally lives at `.context-engineering/config.json`. A chat client can instead receive the complete configuration in its project instructions or load it from a named private record in the selected store. Preserve the resolved role/property mappings, verification evidence and workspace identity; a few database links are insufficient. Each client uses its own declared name and last-read marker.

Verify this instruction in a **fresh** session with an ordinary project request. Look for actual catch-up and a verified checkpoint, then have another fresh participant continue. An assistant saying it loaded an instruction is not proof of persistence. Record which client and version were checked. Report untested clients as unverified.

These are standing agent instructions. Runtime hooks can provide additional checks where a client supports them, but this package does not install hooks or a scheduler. Unexpected process termination can prevent a final checkpoint; checkpoints during work bound the recoverable gap. The next wake must reconcile any incomplete operation.
