# Try continuity in your own project

Start with one small project and the [Codex](clients/codex.md) and [Claude Code](clients/claude.md) setup guides. Test each client independently, then transfer work between them. The repository is a development preview; your test results can help establish which combinations actually work.

## 1. Confirm setup in each client

Use this prompt in a new project conversation:

> Use project-work. My context store is Notion. Find this project's existing context and verify what you can read. Tell me the current goal, governing decision, latest unfinished step, and any missing setup. Do not change project records yet.

Use local Markdown/JSON instead if that is your selected store. Supply the intended project destination if it cannot be discovered. Check the actual tool reads and source links. Each client needs its own working connection to the same project; copying a configuration file does not establish access.

## 2. Save a small work segment

Choose a bounded, reversible task such as drafting a checklist or reviewing an existing plan:

> Use project-work. Draft the checklist for the current plan within its approved scope. Save it with its source decisions, what you actually checked, unresolved questions and an exact next step. Prepare a handoff for a fresh reviewer. Do not publish or execute the plan.

Inspect the artifact and checkpoint. A prepared handoff should not claim a receiver has accepted it before that receiver runs.

## 3. Start fresh

Open a new conversation in the same client, then repeat in the other client. Give it only the project destination and handoff locator:

> Use project-work. Receive this handoff. Independently inspect the artifact and current governing sources, verify its consequential claims, and save a separate receipt. Continue the next authorized draft or review step. Keep missing evidence and blocked work explicit.

Check that it finds the real work without the old transcript, retains binding constraints, and links a receipt to the exact packet. Ask the second client to prepare a new handoff, then receive that in the first client.

## 4. Check a change in direction

In a test project, make an explicit authorized decision change between sender and receiver sessions. Leave the old checkpoint intact. The receiver should discover the new decision, preserve unaffected constraints, and adjust only the dependent work. Conflicting authority or an unavailable required source should produce a specific blocker.

For an isolated synthetic trial with recorded prompts and process evidence, follow [the executable continuity guide](continuity.md). Agent runs consume inference and require authenticated CLIs.

## Report the result

Include the client and version, store type, tested commit, scenario, expected behavior, observed behavior and whether you had to repeat context. Separate installation, access, source retrieval, artifact checking and receipt-writing failures. Link sanitized evidence when useful. Keep private workspace URLs, customer records, credentials and raw runtime traces out of public issues.

The local helper can validate packet/receipt structure and digest consistency; source authority and actual execution still need review. A passing test supports the tested route and task, not universal reliability or cost savings.
