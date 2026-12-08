# Use Continuity Skills in a chat app

This guide covers chat apps such as ChatGPT and the Claude apps on web and desktop, plus Notion Agent inside Notion. For Claude Code or Codex, see the [Claude Code](clients/claude.md) and [Codex](clients/codex.md) guides.

Two things work differently in a chat app. The notebook needs a shared store the client can access; this guide uses Notion. And the setup is kept in your project's instructions, because a chat has no project folder to save it in.

## What you need

- A Notion page for the project notebook. An empty page is fine.
- The Notion connection turned on in each chat app you use. Notion Agent already works inside Notion.
- For Claude: a paid plan with code execution turned on.
- `project-work.zip` from the [preview release](https://github.com/chirantan/continuity-skills/releases/tag/v0.1.0). It holds every workflow, including second opinions.

## 1. Add the skill to each app

| App | Where |
| --- | --- |
| Claude (web and desktop) | **Customize** → **Skills** → **+** → **Create skill** → **Upload a skill** |
| ChatGPT | Sidebar → **Plugins** → **Skills** tab → **Add** → **Upload from your computer** |
| Notion Agent | **Library** → **Skills** → **More ways to add a skill** → **Upload skill** |

Each app keeps its own copy, so upload it once per app. Menus change, so check the app's help pages if a step looks different.

## 2. Give the work a project

Use a Claude Project or a ChatGPT Project for each piece of work you want to carry across chats. The project's instructions are where the setup lives, so a new chat can locate the configuration. Each client still needs a working connector. In Notion Agent, use its instructions, or a Custom Agent's instructions.

Without a project, you can paste the settings block from step 4 at the start of a chat instead.

## 3. Run the setup once

In a new chat inside the project, say:

> Use project-work. Set this project up in Notion at [link to your page], with a shared log and an Agent Registry. Call yourself "[name]" in this project. Give me the finished settings as one block I can paste into this project's instructions.

Pick one name per app, such as "Claude (chat)" or "ChatGPT". Other agents use that name to leave work for this one.

The agent looks at what is already on the page and proposes what to create before it creates anything. Once the authorized setup is verified, preserve its full configuration. It includes the artifact registry, all mapped roles and property/status names, workspace identity, policy, verification evidence and this agent's catch-up settings. Do not reduce it to a few database links.

Ask the agent to keep that complete configuration in one private record in the selected store and verify it, or paste the complete configuration into your private project instructions. With a store record, the small block you retain looks like this:

```text
Continuity configuration: <private link to the complete configuration record>
This agent: <the name registered for this client>
```

The linked record contains the complete setup, including the last-read marker locator. Agent Registry and artifact registry are different roles and both mappings must survive. Never put credentials in the block or configuration.

## 4. Paste the settings into the project's instructions

Put the [standing continuity instruction](../shared/activation.md) above the complete configuration or its locator. Keep the block private and scoped to this project.

Then start a fresh chat and give an ordinary project request, without naming a skill or asking it to save. Confirm it retrieves the right sources and leaves a verified checkpoint after useful progress. Have a fresh second client continue from that checkpoint. Until those checks pass in your actual chat app, automatic activation is unverified. These chat surfaces have not yet been tested by this package.

## 5. Work in plain words

| When | Say something like |
| --- | --- |
| Picking up | Pick up where we left off on [project]. |
| Optional explicit checkpoint | Save what we decided and what's left, with links to the work and what you checked. |
| Asking for a review | Review [document] against the notebook. Check its claims and note which version you reviewed. |
| Getting a second opinion | Get a second opinion from [another agent] on [document]. [question] |
| Something feels off | Check this project's notebook for contradictions and missing pieces. Tell me what you find before fixing anything. |

## Two chat apps on one project

Set up each app in its own project, pointing at the same Notion page, each with a different name. Then hand work over in plain words:

1. In Claude: "Draft the proposal within the approved scope." Activated continuity should checkpoint the work without a reminder.
2. In ChatGPT: "Pick up the proposal where we left off."

ChatGPT reads the same notebook and starts from the saved decision and the next step. You paste nothing.

## Second opinions from a chat app

A chat app can't start another agent by itself, so the request waits in the notebook until that agent's next session:

1. In Claude: "Get a second opinion from ChatGPT on [document]." Claude saves the request, tagged for ChatGPT, and tells you it is pending.
2. In ChatGPT: "Answer the second-opinion requests tagged for ChatGPT."
3. Back in Claude: "Pick up ChatGPT's second opinion." Claude checks each point against the sources and reports back.

You still open the second app, and you copy nothing between them. For live answers without switching apps, use Claude Code and Codex on your computer. See [second opinions](second-opinion.md).

## If something goes wrong

| What you see | Likely cause | What to do |
| --- | --- | --- |
| It asks to set up again in every new chat | The settings block isn't in the project's instructions | Do step 4 |
| It says the skill isn't available | Claude: code execution is off. ChatGPT: some workspaces have reported installed skills that don't load | Turn on code execution, or try a new chat and re-upload the skill |
| It can't find the notebook | The Notion connection is off, or the page isn't shared with it | Turn on the connection and share the page |
| It reports a partial catch-up | Notion's query limit, which all your connected apps share | Wait a little and ask it to pick up again; it keeps its place |

## Good to know

- Chat apps have not been tested with these skills yet; Claude Code and Codex have. [Tell me what happens](https://github.com/chirantan/continuity-skills/issues) when you try.
- Agents catch up when a chat starts. A chat that is already open sees another agent's change once you ask it to pick up again.
- A sandbox file is not automatically durable across chats. Keep the complete configuration at the private durable destination selected during setup.
- When a new version comes out, upload it again in each app.

[Back to the README](../README.md)
