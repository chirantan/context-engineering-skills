# Continuity Skills

**Let your next agent pick up where the last one left off.**

Development preview for hands-on testing in Codex and Claude Code. Local interrupted catch-up is tested across both clients; live-store validation remains open.

You work through a plan with Claude, then move to Codex to build it. The next chat needs the decision behind the plan and an accurate account of what has been done. Otherwise, you become the person carrying context between tools.

These skills give participating agents a shared project record. Before working, an agent finds the current sources and unfinished work. After material progress, it leaves a checkpoint the next agent can verify.

Use them for projects that span conversations, especially when you switch agents or ask one to review another's work. Your context stays in a store you choose: **Notion, local Markdown/JSON, or an existing system with a custom adapter.**

[Try it on one project](#try-it-on-one-project) · [See the evidence](docs/warm-start-evidence.md)

## Change agents and keep the work moving

An illustrative workflow: Claude helps you settle a migration plan. You approve a five-customer rehearsal and keep the public rollout blocked. It saves that decision alongside the draft and the missing recovery checklist.

You open Codex and ask it to continue. With the skills installed and access to the same store, it can find the rehearsal decision and take up the checklist. It can also see that the performance benefit is still untested. A later reviewer can inspect the resulting artifact and the recorded verification.

The useful handoff includes what the next agent must check. A cheerful “all done” message would leave that work to you.

```mermaid
flowchart LR
  A[Claude works on a plan] -->|Saves decisions and unfinished work| S[(Shared project context)]
  S -->|Loads current sources| B[Codex continues or reviews]
  B -->|Records changes and verification| S
  S --> C[A later chat picks up the work]
```

This describes the intended workflow, not a measured Claude-to-Codex benchmark. Each participant needs the skill instructions and authorized access to the shared sources.

## Where this earns its keep

| Situation | What becomes possible |
| --- | --- |
| **Switch agents midway through a project** | The next agent retrieves the approved direction and the unfinished step. You can choose a tool for the work in front of you without rebuilding the brief each time. |
| **Ask a second agent to check the first** | The reviewer follows links to the actual artifact and verification evidence. It can distinguish “written” from “tested,” identify an unsupported completion claim, and leave a specific correction. |
| **Return after a week away** | A fresh chat compares the last relevant checkpoint with current decisions. A newer decision can override an old summary, while unfinished work remains discoverable. |
| **Keep a hard-won decision from disappearing** | Record why an approach was rejected and what would justify revisiting it. Later agents can use that reasoning, preserve constraints that still apply, and avoid treating the latest draft as automatic approval. |
| **Build research over many conversations** | Preserve findings with their sources and counterevidence. The next agent can investigate the unresolved question without turning a promising hypothesis into an established fact. |
| **Recover work after an interruption** | A saved operation record shows which changes were verified and which remain uncertain. The next agent can check whether a timed-out save succeeded before creating a duplicate. |

Traceability changes the next action. When a reviewer sees that a deployment pause came from the owner, it knows to preserve it during an edit. When a handoff shows that a test never ran, it knows what to verify before reporting completion. The history supplies evidence for the work ahead.

## Start a new conversation warm

A useful start means the agent can explain the current goal, identify the governing decision and take the next step. It also knows which evidence is missing.

`resume-context` starts with a compact set of relevant sources. It follows references when there is a gap or conflict, while older history stays available for questions that need it. Binding constraints stay in the working context even when a retrieval budget is tight.

We measured the text involved in a reproducible synthetic example. With **50 archived notes**, replaying all records used **9,249 tokens**. Loading the current records plus the resume instructions, record model, local adapter and configuration used **5,014 tokens** with `o200k_base`: **45.8% fewer in that example**. All eight explicit constraints remained present. This measures the resume path; the project-work router, selected principles and handoff processing add task-dependent overhead.

The overhead matters. With zero archived notes, the same comparison was **829 versus 5,014 tokens**. This supports a narrower claim: selective loading can keep irrelevant history out of startup as a project grows. It does not establish optimal token use, lower API bills or better answers. The experiment uses fixed routes; it does not test an agent's retrieval choices. [Inspect the method, full results and reproduction steps](docs/warm-start-evidence.md).

## Why I built this

This grew out of the Notion context system I use with agents. In my own work, they have consistently picked up what the previous agent did. I want that continuity when I choose a different tool or open a fresh conversation.

That is my experience with the system, not a guarantee that an agent can never miss context. The protocols make missing evidence and incomplete handoffs visible so the next agent can address them.

## Try it on one project

Clone the source:

```sh
git clone https://github.com/chirantan/continuity-skills.git
cd continuity-skills
```

Follow the [Codex install guide](docs/clients/codex.md) or [Claude Code install guide](docs/clients/claude.md), then use the [first-run test](docs/try-it.md) to check continuity in your own setup.

Start with `project-work`, the entry point that bundles the three workflows and five principle references. Install the companion skills when you want to invoke them directly. [Installation and setup details](docs/get-started.md).

Start with:

> Use project-work. Set this project up with Notion, then tell me the current decision and the next unfinished step.

Choose local Markdown/JSON instead if that fits your workflow. Setup maps existing records before proposing additions. For another agent, point its setup at the same project sources.

At a useful stopping point:

> Use save. Save what we decided and what remains unfinished, with links to the work and its verification.

When you want a check:

> Use audit-context. Check this project's context and handoffs. Report conflicts and missing evidence before making repairs.

| Skill | Its part in the collaboration |
| --- | --- |
| `project-work` | Coordinate the work, relevant principles and verified handoff |
| `resume-context` | Establish what governs the next action |
| `save` | Leave useful, verifiable context for the next participant |
| `audit-context` | Find contradictions and gaps in the shared record |

Work and routine entries carry relevance tags themselves. On wake, each agent reads its relevant new entries from that same trail; there is no separate notification log. [How catch-up works](docs/continuity.md#use-the-existing-trail-to-catch-attention).

For routine use, activate `project-work` in each agent's project instructions. Follow the [Codex](docs/clients/codex.md) and [Claude Code](docs/clients/claude.md) guides. The [shared handoff contract](shared/handoff.md) binds a receiver's acknowledgement to the exact packet it checked. They can then run as part of normal work. Your client controls when instructions run; these skills do not supply a background scheduler or push updates into a conversation already in progress. Before relying on shared state again, the agent needs to refresh it.

Claude Code commands: `/save`, `/resume-context`, `/audit-context`. In Codex, invoke `$save`, `$resume-context`, `$audit-context`. Install the corresponding workflow folders for direct invocation. [Updating an earlier installation](docs/get-started.md#updating-an-earlier-installation).

## Principles that carry across tools

Five small skills govern how the work proceeds: **consult current sources**, **preserve decisions and scope**, **surface conflicts**, **make uncertainty actionable**, and **leave work verifiable**. The entry point loads them when relevant. They help a reviewer challenge an unsupported claim, keep surviving constraints through a change in direction, and leave an interruption recoverable. Project-specific principles stay in their own registered source.

The shared-store pattern already appears in the author's work. The packaged router and explicit receiver contract are new. [What the usage inspection found](docs/usage-evidence.md).

## What has been checked

The Python helpers, packaging and local test fixtures pass **58 automated tests**. These checks are separate from the agent trials. The earlier three-workflow baseline passed **17 behavioral scenarios** exercised by three independent agents. Executed fault trials covered a save that succeeded despite a timeout and an edit that encountered a newer owner constraint. Other scenarios covered stale summaries, missing context and conflicting authority.

The [test report](docs/test-results.md) distinguishes actual fixture writes from simulated context exercises. The [source audit](docs/source-audit.md) records the source system's remaining limits. The live Codex sender and fresh Codex receiver control passed, including a changed decision between sessions. Two independent failure trials preserved blocked outcomes and recovery steps. That earlier Claude receiver stopped at authentication. A later actual Codex → Claude → Codex trial tested interrupted catch-up: the corrected run recovered every relevant entry, incorporated the review, and used one shared log. The trials exposed unnecessary other-marker reads, false review findings, a late operation checkpoint and an extra marker advance over the writer's own appends. Targeted regressions passed after the fixes; the evidence preserves the failures too. This local trial does not establish live Notion behavior, production reliability or token savings.

[Setup guide](docs/get-started.md) · [Development and verification](docs/development.md) · [MIT license](LICENSE)

Public development preview. Local cross-provider catch-up tested; live-store validation remains open.
