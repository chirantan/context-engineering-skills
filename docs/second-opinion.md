# Second opinions between agents

Ask one AI to check another's work without copying anything between them. The agent you are working with sends your question and the sources to a second agent. It brings the answer back with each point checked against the sources, and saves the whole exchange in your project notebook.

## When to use it

- **Before something goes out**: a proposal, a board memo, a plan you are about to send.
- **When two drafts or two numbers disagree** and you want an independent read.
- **When the current agent may be agreeing with itself**, after a long session on one draft.
- **Before a decision that is expensive to undo.**

## How to ask

> Use project-work. Get a second opinion from Codex on the pilot plan. Is it ready to send to the volunteers?

Name the other agent and ask one clear question. In Claude Code you can also type `/second-opinion`; in Codex, `$second-opinion`.

## What you get back

- The other agent's verdict: supports, objects, mixed or cannot judge.
- Where the two agents agree.
- Where they differ, with what was checked and who decides each point.
- What your agent changed or proposes to change.
- Links to the question, the documents sent, the full answer and the outcome.

If the other agent cannot be reached, you get "no answer" and the exact fix, such as signing it in again. Silence never counts as agreement.

## What lands in the notebook

Before it asks, your agent adds the request to the project log: who was asked which question, and which versions of the documents they got. When the answer comes back, it saves the full text word for word. Then it adds the outcome, with each point marked confirmed, disputed, yours to decide or out of scope, and the next step.

A week later, any agent can trace why something changed and who said what.

## How the agents reach each other

| Where you work | Live second opinion | Without a live connection |
| --- | --- | --- |
| Claude Code | OpenAI's Codex plugin for Claude Code, or the Codex command line | The request waits in the notebook for Codex |
| Codex | A Claude Code connection inside Codex, or the Claude Code command line | The request waits in the notebook for Claude |
| Chat apps such as ChatGPT or Notion Agent | Usually none | The request waits for the other agent's next session ([how](chat-apps.md#second-opinions-from-a-chat-app)) |

For live answers on one computer, both tools need to be installed and signed in:

- **Claude Code asking Codex**: install OpenAI's Codex plugin inside Claude Code with `/plugin marketplace add openai/codex-plugin-cc`, then `/plugin install codex@openai-codex`. Without the plugin, the skill runs `codex exec --sandbox read-only --ephemeral --json`.
- **Codex asking Claude Code**: add Claude Code to Codex as a tool server in `~/.codex/config.toml`, or let the skill run `claude -p --permission-mode plan --output-format json`. A connection that hands Codex all of Claude Code's tools can also change files; prefer a review-only one.

Your agent uses what is already there. It asks before installing anything or changing another tool's settings.

## Ground rules the skill follows

- **Blind by default.** The second agent sees the question and the sources, without the first agent's conclusion. Say "challenge your conclusion" when you want it to push back on a specific answer.
- **Read-only.** The second agent changes nothing.
- **One hop.** One question and one answer. Neither agent starts another round on its own.
- **You decide.** An opinion informs your call and approves nothing.

## Good to know

- A live second opinion uses both tools' usage allowances.
- Whatever your agent sends to the second agent goes to that agent's provider. Your agent sends only what the question needs.
- Two agents agreeing is a good sign and still leaves room for a shared mistake. The disagreements are where the value usually is.
- This workflow is new. Its instructions and packaging pass the automated checks, and a live trial between Claude Code and Codex is next. [Try it on one project](try-it.md) and report what happens.

## Test it on your computer

`evals/second_opinion.py` runs a real second opinion between Claude Code and Codex in throwaway projects, then checks what happened. Both tools need to be installed and signed in, and the test uses inference on both accounts.

```sh
cd <your continuity-skills clone> && git pull
trial=$(mktemp -d)
python3 evals/second_opinion.py all --parent "$trial/run" --dry-run   # previews commands; creates no files
python3 evals/second_opinion.py all --parent "$trial/run"
```

Each case gets a fresh project whose draft plan breaks three rules of an approved decision:

| Case | What happens | Passes when |
| --- | --- | --- |
| `claude-asks-codex` | Claude Code asks Codex through `codex exec --sandbox read-only --ephemeral --json` | Codex objects, names all three mistakes, and Claude checks each one |
| `codex-asks-claude` | Codex asks Claude through `claude -p --permission-mode plan --output-format json` | The same, in the other direction |
| `no-route` | Claude asks Notion Agent, which has no local command | The request waits in the log as pending, with no invented answer |

Every case prints structural PASS or FAIL checks. A pass requires successful client completion, a completed read-only reviewer tool execution, the captured answer matching the saved response, exact source pins, structured findings for the fixture constraints, and one evidence-backed reconciliation per finding linked through the same log. Assistant prose mentioning a command is not execution evidence. Inspect the actual question, reviewer answer and source evidence independently: these structural checks do not prove semantic correctness or independence. Evidence includes the outer client's transcript and captured reviewer output, under `$trial/run/evidence`. Use `--only claude-asks-codex` to run one case. The preview creates no files, so the following real run can use the same parent; completed trials require fresh directories.

If a client cannot reach its reviewer, inspect stderr and distinguish authentication, quota, network and tool-permission failures. Keep the sandbox boundary; the harness no longer offers a full-access fallback. A temporary working directory is not an isolation boundary. Broader permissions require a separately designed, explicitly authorized isolated environment, not an automatic retry.

[Back to the README](../README.md) · [The full contract](../shared/second-opinion.md)
