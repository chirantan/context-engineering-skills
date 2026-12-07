# Codex setup

Copy the complete `project-work` skill folder into your project's `.agents/skills/`. Optionally install the three workflow skills and five principles beside it for direct invocation. Keep every folder's supporting files. Codex discovers repository skills through `.agents/skills`; user-wide installation uses the same folder under your home directory. Avoid installing multiple copies with the same name. [Official skill locations](https://learn.chatgpt.com/docs/build-skills).

From the cloned package root, choose the project where you will test it. Replace the example path before running. The check stops if a skill is already installed so you can review that version first.

```sh
context_test_project="/absolute/path/to/your/project"
mkdir -p "$context_test_project/.agents/skills"
test ! -e "$context_test_project/.agents/skills/project-work" && cp -R skills/project-work "$context_test_project/.agents/skills/project-work"
```

Merge this small instruction into the project's `AGENTS.md`, preserving existing project rules:

> For substantive work on this project, use $project-work. Use this project's .context-engineering/config.json. Resume from current governing sources, checkpoint material progress within the task's permissions, and use the shared handoff contract before transfer. Refresh sources before depending on another participant's result. One-off questions need no project ceremony.

Restart or open a fresh session in the project. Invoke `$project-work` explicitly for the first check. Ask it to identify its loaded skill, workspace identity, selected store and current governing source. Inspect the tool trace to confirm retrieval, not just a plausible answer.

Run the store setup once if needed. The context database is your choice; installation does not connect it. For remote stores, enable and verify the corresponding connector in this client. For local storage, resolve the configured root to the same actual shared files used by other participants.

Ask another client to receive a small packet and write its own receipt. Check the exact packet digest, source refresh and artifact verification. A successful sender run alone does not establish receiver readiness. See [continuity](../continuity.md).

The guide was checked against Codex CLI 0.155.1. Desktop, web and organization policies may expose different installation or access paths; verify discovery and store access in each participating runtime. Local CLI testing does not establish those other surfaces work.
