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

- **Claude Code asking Codex**: install OpenAI's Codex plugin inside Claude Code with `/plugin marketplace add openai/codex-plugin-cc`, then `/plugin install codex@openai-codex`. Without the plugin, the skill runs `codex exec --sandbox read-only`.
- **Codex asking Claude Code**: add Claude Code to Codex as a tool server in `~/.codex/config.toml`, or let the skill run `claude -p --permission-mode plan`. A connection that hands Codex all of Claude Code's tools can also change files; prefer a review-only one.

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

[Back to the README](../README.md) · [The full contract](../shared/second-opinion.md)
