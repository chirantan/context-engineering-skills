# Continuity Skills

**Stop being the clipboard between your AI tools.**

You research with ChatGPT and write with Claude. Every time you switch, you paste the brief again and explain what was already decided. Then you wonder whether the new tool knows which parts are finished.

Continuity Skills give your AI tools a shared project notebook. Before an agent starts work, it reads the notebook. When it stops, it writes down what was decided, what got done, what was actually checked and what comes next. The next agent, in the same tool or a different one, picks up from there.

```mermaid
flowchart LR
  A[Claude on Monday] -->|saves a note| N[(Project notebook)]
  N -->|reads the note| B[ChatGPT on Tuesday]
  B -->|saves a note| N
  N -->|reads the note| C[Notion Agent on Friday]
```

## When to use it

Use it whenever one piece of work passes through more than one AI chat.

- **You use different tools for different steps.** Research in one tool and writing in another.
- **You hit a message limit halfway through** and want to carry on somewhere else today.
- **You want a second opinion.** One AI drafts and another checks the claims before anything goes out. Your agent can ask the other one directly and bring back the answer. [How second opinions work](docs/second-opinion.md)
- **You come back after a break** and the old chat is gone, or too long to scroll through.
- **Several AI helpers share a project**, some of them on a schedule, and each needs to know what the others did.
- **You hand work to a colleague** who uses their own AI.

Skip it for one-off questions and for work that starts and finishes in a single chat.

## What the next agent finds in the notebook

| It finds | So it can |
| --- | --- |
| The latest decisions and who made them | Follow the newest call while the rules it left untouched stay in force |
| What was checked, and how | Tell finished work apart from work that only says "done" |
| What's unfinished, and the next step | Start where the last agent stopped, without you scrolling back through old chats |
| What's still a guess | Keep a hunch labelled as a hunch, with the evidence against it |
| Options you turned down, and why | Leave them alone until the reason changes |

When you ask one agent to take over or review another's work, it checks the claims against the notebook before building on them, and notes which version it reviewed. If something is missing, it names the gap and keeps going with the parts it can do.

## A quick example

*Imagined, to show the idea.*

A freelance consultant is writing a proposal. On Monday she works in Claude: the client rules out a discount, and two of five sections get drafted. With continuity activated in the project instructions, Claude checkpoints the decision and unfinished draft as it works.

On Tuesday she's out of Claude messages. She opens ChatGPT and types:

> Pick up the client proposal where we left off.

ChatGPT reads the notebook and finds the no-discount decision. It drafts section three and mentions that nobody has checked the pricing table against the client's budget yet. She didn't paste a thing.

## How to use it

**Working in a chat app such as ChatGPT or Claude?** The [chat app guide](docs/chat-apps.md) walks through every step for chat. The steps below cover chat apps as well as Claude Code and Codex.

### 1. Choose where the notebook lives

**Notion** is the documented shared-store option for chat apps. Each participating tool needs a working connection to the same pages. Other remote stores can work through a verified custom adapter; a local-only folder needs a client that can access it.

**A folder on your computer** works when your AI tools can open files there, as Claude Code and Codex can.

If your project records already live in another system, the [setup guide](docs/get-started.md) explains how an agent can use them.

### 2. Add the skill to each AI tool

Download **project-work.zip** from the [preview release](https://github.com/chirantan/continuity-skills/releases/tag/v0.1.0). It includes the workflows and principle references. You can also [build the archives from source](docs/development.md). Add it to every tool that will work on the project:

| Tool | Where to add it |
| --- | --- |
| ChatGPT | Sidebar → **Plugins** → **Skills** tab → **Add** → **Upload from your computer** |
| Claude (web and desktop) | **Customize** → **Skills** → **+** → **Create skill** → **Upload a skill**. Needs a paid plan with code execution turned on. |
| Notion Agent | **Library** → **Skills** → **More ways to add a skill** → **Upload skill** |
| Claude Code or Codex | Follow the [Claude Code](docs/clients/claude.md) or [Codex](docs/clients/codex.md) guide |

Menus change, so check each tool's help pages if a step looks different.

### 3. Connect each tool to the notebook

The skill tells an agent how to work. A connection lets it reach your notebook. Turn on the Notion connector in each tool and share the project page with it. If the notebook is a folder, give each tool access to that folder. Every tool needs its own connection.

### 4. Run the setup once and keep it

Ask:

> Use project-work. Set this project up in Notion at [page]. Call yourself "[name]" here. Then tell me the latest decision and the next unfinished step.

The agent looks at what's already on the page and suggests where things should go before it creates anything. Then keep the complete setup where the next session will find it:

- **In a chat app**, keep the complete configuration in private project instructions, or keep it in one private store record and put its link plus this agent's name in the instructions. This preserves the mapped properties and artifact registry as well as the shared log. [Step by step](docs/chat-apps.md)
- **In Claude Code or Codex**, setup keeps the configuration in the project folder and adds the [standing continuity instruction](shared/activation.md) to the project's instructions, preserving existing rules.

The standing instruction makes catching up and checkpointing part of ordinary work. Verify it once with a fresh session and a normal work request before relying on it. A configured connection alone does not establish automatic activation.

### 5. Talk to it in plain words

After activation, ask for the work in ordinary words. Explicit skill commands remain available when you want a particular checkpoint or audit:

| When | Say something like |
| --- | --- |
| Picking up | Pick up where we left off on [project]. |
| Optional explicit checkpoint | Save what we decided and what's left, with links to the work and what you checked. |
| Asking for a review | Review [document] against the notebook. Check its claims and note which version you reviewed. |
| Getting a second opinion | Get a second opinion from [another agent] on [document]. [question] |
| Something feels off | Check this project's notebook for contradictions and missing pieces. Tell me what you find before fixing anything. |

## Where it saves the day

- **Out of messages at 11pm.** Claude hits its limit halfway through a proposal. ChatGPT finishes it from the notebook.
- **Approved words, unapproved send.** The editor agent approved a newsletter's wording. The scheduling agent sees the approval covers the wording only and asks before sending.
- **The headcount moved.** The host raises the guest count from 18 to 37 midweek. The next agent updates what depends on numbers and keeps every other rule.
- **"All done," said the agent.** A reviewing agent looks for evidence of the list cleanup and finds it still marked as planned.

[See all 50 use cases](docs/use-cases.md)

## Good to know

- **Agents catch up when you start them.** Nothing runs in the background, so an open chat won't see another agent's change until you ask it to pick up again.
- **Your notebook stays yours.** The skills are written instructions. They add no server and need no new account.
- **It makes gaps visible.** When something is missing or two notes disagree, the agent says exactly what and keeps going with the parts it can do.
- **Early days.** This is a development preview. It has been tested in Claude Code and Codex, including work passed from Codex to Claude and back. See the [automatic-continuity trial](docs/automatic-continuity.md) for what standing instructions have actually been tested to do. The other tools in the table above accept the same skill format, and testing there is next. [Try it on one project](docs/try-it.md) and [tell me what happened](https://github.com/chirantan/continuity-skills/issues).

## Why I built this

I run my own business with several AI agents sharing one Notion notebook. When I audited it, the notebook held 113 decisions and 654 logged events, and the agents kept picking up each other's work. Continuity Skills package that habit for anyone who switches tools in the middle of a project.

Chirantan

## For developers

- Install in [Claude Code](docs/clients/claude.md) or [Codex](docs/clients/codex.md), or read the [full setup guide](docs/get-started.md). Claude Code also offers `/project-work`, `/save`, `/resume-context`, `/audit-context` and `/second-opinion`; Codex uses the same names with `$`.
- [How the shared record works](docs/continuity.md) and [the record model](shared/model.md)
- Evidence: [test results](docs/test-results.md), [startup token measurement](docs/warm-start-evidence.md), [source audit](docs/source-audit.md) and [usage notes](docs/usage-evidence.md)
- [Development and verification](docs/development.md)
- [MIT license](LICENSE)
