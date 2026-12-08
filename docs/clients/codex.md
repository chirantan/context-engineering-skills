# Continuity Skills for Codex

Copy `project-work`, `save`, `resume-context`, `audit-context` and `second-opinion` into your project's `.agents/skills/` to enable the entry point and four direct workflow commands. The five principle skills are optional separate installs. Keep every folder's supporting files. Codex discovers repository skills through `.agents/skills`; user-wide installation uses the same folder under your home directory. Avoid installing multiple copies with the same name. [Official skill locations](https://learn.chatgpt.com/docs/build-skills).

From the cloned package root, choose the project where you will test it. Replace the example path before running. The loop leaves an existing installation in place so you can review that version before updating it.

```sh
context_test_project="/absolute/path/to/your/project"
mkdir -p "$context_test_project/.agents/skills"
for skill in project-work save resume-context audit-context second-opinion; do
  destination="$context_test_project/.agents/skills/$skill"
  if test -e "$destination" || test -L "$destination"; then
    echo "Already installed: $skill. Review the existing version before updating."
  else
    cp -R "skills/$skill" "$destination"
  fi
done
```

Merge the [standing continuity instruction](../../shared/activation.md) into the project's `AGENTS.md`, preserving existing project rules. Specify `.context-engineering/config.json` and the declared agent name alongside it. Setup should update an existing continuity block instead of adding duplicates.

Restart or open a fresh session in the project. Invoke `$project-work` explicitly for the first check. Ask it to identify its loaded skill, workspace identity, selected store and current governing source. Inspect the tool trace to confirm retrieval, not just a plausible answer.

Run the store setup once if needed. The context database is your choice; installation does not connect it. For remote stores, enable and verify the corresponding connector in this client. For local storage, resolve the configured root to the same actual shared files used by other participants.

Ask another client to receive a small packet and write its own receipt. Check the exact packet digest, source refresh and artifact verification. A successful sender run alone does not establish receiver readiness. See [continuity](../continuity.md).

The guide was checked against Codex CLI 0.155.1. Desktop, web and organization policies may expose different installation or access paths; verify discovery and store access in each participating runtime. Local CLI testing does not establish those other surfaces work.

## Direct workflows

Use `$save` to preserve progress, `$resume-context` to reconstruct current context, `$audit-context` to inspect integrity, and `$second-opinion` to ask another agent and bring back a checked answer ([how it works](../second-opinion.md)). Keep `$project-work` as the routine entry point. The built-in `/resume` command retains its session-switching meaning.

If you installed an earlier version, follow the [rename migration](../get-started.md#updating-an-earlier-installation).

After setup, verify activation in a fresh session with an ordinary project request, without a skill or save reminder. Inspect the actual catch-up and durable checkpoint, then have another fresh client continue. See the [automatic-continuity trial](../automatic-continuity.md).
