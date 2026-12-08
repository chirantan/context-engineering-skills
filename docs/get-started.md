# Set up Continuity Skills

Install any folder from `skills/` using your client's skill mechanism. Start with `project-work`, which bundles the workflows and principle references. The other nine folders offer direct workflow or principle invocation, including `second-opinion` for checked answers from another agent. Workflow folders include setup and handoff helpers; principle folders stay small. If you have individual ZIPs, import or extract them according to your client. The full source bundle, `continuity-skills.zip`, contains the skill folders directly.

The participating agent must be able to read skill instructions and access the selected context store. Skill installation does not connect accounts or grant access. Give every participating agent the same project destination and equivalent role mappings; machine-specific local paths can differ. The store must actually be shared or synchronized if agents run on different machines.

Use the [Codex guide](clients/codex.md) or [Claude Code guide](clients/claude.md) for client discovery and activation.

## Choose the store

Ask the agent to use `project-work` and name your store if you already know it. Otherwise setup offers Notion, local Markdown/JSON, or a custom adapter for an existing system.

For Notion, enable an appropriate connector and supply the intended project page. Setup maps existing pages and databases and verifies the available operations. For local storage, supply the intended project directory. A custom store needs a verified adapter mapping; the package does not ship a database driver for every service.

The local mapping lives at `.context-engineering/config.json` under your project, or at an explicit path you provide. Keep it private. Do not copy credentials into it. Configuration is not authorization to write or publish. A read-only request returns a proposed setup without creating files.

Python 3.10+ is optional for the local setup helper. The instructions also work through the agent's normal tools. After choosing local storage, the helper can create an unverified configuration:

```sh
python3 skills/resume-context/scripts/configure.py init --store markdown --root ./context --output .context-engineering/config.json
python3 skills/resume-context/scripts/configure.py validate .context-engineering/config.json
```

For Notion, use `--store notion` with the existing root URL. The helper writes only a local configuration file. The agent still needs to map the live schema and verify access. It creates no remote databases by itself.

## Make continuity part of normal work

Install the [standing continuity instruction](../shared/activation.md) in each participating client's project instructions, preserving unrelated rules. Keep the complete private configuration, or its verified private locator, and this client's declared name alongside it. See [chat configuration](chat-apps.md) when there is no durable project folder.

Verify activation in a fresh session with an ordinary work request, without a skill or save reminder. Inspect the actual retrieval and checkpoint in the existing trail. A configured connection is not yet a verified automatic workflow.

This is a protocol the agent follows when it runs. It is not a background notification service, scheduling mechanism or guarantee that all open chats hold identical state. Concurrent writers must follow the chosen adapter's coordination rules.

## Check the first handoff

Have one agent preserve a small real work segment. Open a fresh conversation with another configured agent and ask it to resume read-only. Check whether it identifies the governing decision and exact unfinished step, with source links. Ask it what remains unverified.

If it cannot read the shared source or reconcile an authority conflict, a useful result is a precise dependency. Restore access or resolve that decision before proceeding with the affected work. Keep the original evidence available for review.

## Updating an earlier installation

### Continuity Skills rebrand

The project is now called **Continuity Skills**, with its repository at [chirantan/continuity-skills](https://github.com/chirantan/continuity-skills). For an existing clone, update its remote:

```sh
git remote set-url origin https://github.com/chirantan/continuity-skills.git
```

The combined source archive is now `continuity-skills.zip`. All nine skill names and individual archive names stay the same, including `project-work`, `save`, `resume-context` and `audit-context`. Existing installations need no command changes for this rebrand. Keep the private `.context-engineering/config.json` path and existing store records; no configuration or data migration is needed. Historical evaluation artifacts retain their original wording and hashes.

### Earlier workflow names

The three workflow skills now use shorter names:

| Earlier folder | Current folder |
| --- | --- |
| `preserve-project-knowledge` | `save` |
| `resume-project-work` | `resume-context` |
| `audit-context-integrity` | `audit-context` |

Pull the updated repository. Install the three current folders into each client's skill location and refresh the installed `project-work` folder with the updated bundled references. Preserve local customizations before replacing any installed folder. After checking those customizations, remove the obsolete workflow folders from that client's skill location to avoid duplicate discovery. Update any project instructions that name the old skills, then open a fresh session and verify the new names load.

No aliases under the old names are shipped. Existing context-store configuration, records and handoff packets keep their identities. Historical test artifacts retain the names and hashes recorded during those runs; new scenario definitions target the current names.
