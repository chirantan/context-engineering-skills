# Claude Code setup

Copy the complete `project-work` folder to the project's `.claude/skills/`. Optional companion skills can live beside it. Preserve references and scripts. Project skill discovery uses `.claude/skills`; personal skills use that folder under your home directory. A same-named personal or enterprise skill may take precedence, so check which definition loads. [Official skill documentation](https://code.claude.com/docs/en/skills).

From the cloned package root, choose the project where you will test it. Replace the example path before running. The check stops if a skill is already installed so you can review that version first.

```sh
context_test_project="/absolute/path/to/your/project"
mkdir -p "$context_test_project/.claude/skills"
test ! -e "$context_test_project/.claude/skills/project-work" && cp -R skills/project-work "$context_test_project/.claude/skills/project-work"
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
