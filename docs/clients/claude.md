# Continuity Skills for Claude Code

Copy `project-work`, `save`, `resume-context`, `audit-context` and `second-opinion` into the project's `.claude/skills/` to enable the entry point and four direct workflow commands. The five principle skills are optional separate installs. Preserve references and scripts. Project skill discovery uses `.claude/skills`; personal skills use that folder under your home directory. A same-named personal or enterprise skill may take precedence, so check which definition loads. [Official skill documentation](https://code.claude.com/docs/en/skills).

From the cloned package root, choose the project where you will test it. Replace the example path before running. The loop leaves an existing installation in place so you can review that version before updating it.

```sh
context_test_project="/absolute/path/to/your/project"
mkdir -p "$context_test_project/.claude/skills"
for skill in project-work save resume-context audit-context second-opinion; do
  destination="$context_test_project/.claude/skills/$skill"
  if test -e "$destination" || test -L "$destination"; then
    echo "Already installed: $skill. Review the existing version before updating."
  else
    cp -R "skills/$skill" "$destination"
  fi
done
```

Use the same project instruction as the Codex guide in `AGENTS.md`. For explicit cross-version loading, merge this import into `CLAUDE.md` without replacing its other contents:

```markdown
@AGENTS.md
```

Claude Code supports this import. Recent versions can also load `AGENTS.md` directly under specific instruction-file settings; the import keeps the shared instruction explicit. [Official memory documentation](https://code.claude.com/docs/en/memory).

Open a fresh session in the project and invoke `/project-work` for the first check. Verify the loaded skill, workspace identity, context-store destination and actual source retrieval. A selector entry alone proves discovery, not correct behavior.

Configure and verify the selected store in this runtime. A connector enabled in another app does not imply Claude has it. Do not copy credentials into the shared configuration. Use the same semantic role mappings and workspace identity; local path differences are acceptable only if they reach the same shared content.

Receive a packet from Codex, independently inspect its artifact and governing decisions, then write a receipt tied to its exact digest. Send a new packet back and have a fresh Codex session repeat the check. See [continuity](../continuity.md).

This guide targets Claude Code, with local CLI 2.1.296 available for testing. Cowork and cloud sessions have different skill installation surfaces. Do not infer their support from a local Code run; install through that surface's documented mechanism and repeat the access and handoff check.

## Direct workflows

Use `/save` to preserve progress, `/resume-context` to reconstruct current context, `/audit-context` to inspect integrity, and `/second-opinion` to ask another agent and bring back a checked answer ([how it works](../second-opinion.md)). Keep `/project-work` as the routine entry point. The built-in `/resume` command retains its session-switching meaning.

If you installed an earlier version, follow the [rename migration](../get-started.md#updating-an-earlier-installation).

After setup, verify activation in a fresh session with an ordinary project request, without a skill or save reminder. Inspect the actual catch-up and durable checkpoint, then have another fresh client continue. See the [automatic-continuity trial](../automatic-continuity.md).

When testing automatic discovery, verify that `project-work` is advertised by the client. The tested restricted CLI invocation omitted project skills; use normal startup with the intended permissions and check the actual loading. A manually read skill after an explicit reminder does not prove automatic activation.
