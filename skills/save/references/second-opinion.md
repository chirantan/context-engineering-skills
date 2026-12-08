# Second opinion contract, version 1

A second opinion asks one other agent to answer one bounded question about pinned sources, then brings the answer back with every point checked. The request and the answer are separate records in the same project trail, and so is the requester's reconciliation. An opinion is evidence for the owner. It approves nothing and assigns nothing.

## Request

Persist the request before contacting the reviewer. Use `schema_version: 1`, `kind: "second-opinion-request"` and these fields:

| Field | Required content |
| --- | --- |
| `id`, `project`, `requester`, `reviewer`, `created_at` | Stable request and project identities, both agent names from the Agent Registry when configured, timezone-aware time |
| `question` | One answerable question about the subject, in the user's terms |
| `mode` | `blind` (default): sources and question only. `informed`: also includes the requester's labelled conclusion for the reviewer to challenge |
| `sources` | Array of `{id, locator, revision}` the reviewer must read; `sha256` for local file bytes. Include governing decisions that bound the answer |
| `shared_excerpts` | Text sent to a reviewer that cannot open the store itself, each with its source `id` and revision |
| `constraints` | Read-only; answer only; do not consult another agent; plus any scope or confidentiality limits that apply |
| `route` | One of the [routes](#routes) below |
| `operation_id` | The recoverable operation that links the request, response and reconciliation |

Share only what the user's authorization covers. The reviewer may run at another provider. Leave out credentials, along with anything the question does not need or the governing policy keeps inside the store.

## Message to the reviewer

Send the request in plain words. Keep the structure so the answer can be parsed and checked:

```text
Second opinion requested by <requester> for project <project>, request <id>.
Answer only. Do not edit, publish, message anyone or consult another agent.

Question: <question>

Read these sources and name the revision you read:
- <id>: <locator> (revision <revision>)

Decisions and limits that bound the answer:
- <decision or constraint, with source id>

Reply with:
1. Verdict: supports, objects, mixed or cannot-judge.
2. Findings: each claim you assessed, your position, your reason and the exact evidence (source id plus excerpt or field).
3. What you could not open or check.
```

In `informed` mode, add the requester's conclusion under a heading that labels it as the claim to challenge. A blind review sends no conclusion or preferred answer.

## Opinion record

Save the reviewer's complete response unchanged as evidence, then a parsed record with `schema_version: 1`, `kind: "second-opinion"`, `id`, `request_id`, `reviewer`, `route`, `received_at`, `verdict`, `findings`, `sources_read`, `response` and `limits`.

- `verdict` is `supports`, `objects`, `mixed` or `cannot-judge`. Use `no-answer` when no answer arrived, for any reason. Silence never becomes agreement.
- Each `findings` entry has `claim`, `position`, `reason` and `evidence`, as stated by the reviewer.
- `sources_read` lists `{id, observed_revision}` as the reviewer reported them. A missing or different revision is a limit to record.
- `response` locates the full unchanged text.

The record states what the reviewer said. The requester's view of each finding goes into the reconciliation.

## Reconciliation

The requester re-opens the exact source behind each finding before agreeing or disputing it. Each entry names the `finding` by its exact claim or stable finding ID and its `outcome`, with `evidence`. Reconcile every finding exactly once; record the request ID on the reconciliation. Outcomes:

| Outcome | Meaning |
| --- | --- |
| `confirmed` | The requester reproduced the point from the pinned or current source |
| `disputed` | The requester's evidence contradicts the point; both views stay visible |
| `owner-decision` | The point depends on a choice only the owner can make |
| `out-of-scope` | The point falls outside the question or the authorized work |

Add a `next_action` with `owner` and `action`. A confirmed in-scope correction is applied only when the current task authorizes edits; otherwise it is proposed.

## Trail

Use existing log entries, each with one writer:

1. The requester appends a `work` entry for the request, tagged with the reviewer's name. With the `trail` route, this tag is the whole delivery.
2. With a live route, the requester appends a `work` entry that records the reviewer's answer and links the full response. The entry names the reviewer as the source of the content. With the `trail` route, the reviewer appends its own `work` entry linked to the request and tagged with the requester's name.
3. The requester appends a `work` entry with the reconciliation and the outcome shown to the user, then closes the operation once every link is verified.

No separate notification or event entry is needed. A failed write leaves the operation `sync-pending` with its recovery step.

## Routes

Choose the first route that already exists. Installing software or changing another agent's configuration, its sandbox included, needs the user's explicit authorization.

| Route | When it exists | Read-only form |
| --- | --- | --- |
| `tool` | A plugin or tool server in the current client sends prompts to the reviewer | Use the bridge's review or consult action. Avoid actions that delegate edits |
| `command` | The reviewer's command-line client is installed and signed in on a machine your authorized shell can reach | Codex: `codex exec --sandbox read-only --ephemeral --json "<message>"`. Claude Code: `claude -p "<message>" --permission-mode plan --output-format json` |
| `trail` | Both agents use the same project store | The tagged request entry; the reviewer answers on its next wake |

Capture the command result, its exit status and the structured output. For Codex, the last completed agent message before `turn.completed` is the final answer; for Claude, use the successful result envelope. Keep that full answer unchanged alongside the execution evidence. A failed or truncated response does not establish a complete answer.

Run a command from the project directory with a bounded timeout. Codex expects a Git repository there; outside one, add `--skip-git-repo-check` only when the user agrees. A tool server that exposes the reviewer's full tool set gives it write access; prefer a review-only bridge. Chat apps usually have no live route to another agent, so they use the trail.

Any login, quota, permission or timeout failure is `no-answer` with the exact recovery step, such as signing the reviewer in again. Allow at most one retry for a transient failure. Never ask for credentials in chat.

## One hop

A second opinion is one request and one answer. The reviewer does not ask a further agent, and a reviewer's answer never triggers a new request automatically. Ask again only when the user asks, or when the question has materially changed and the user approves another round.

## Examples

Synthetic. Adapt field names to the selected store.

```json
{
  "schema_version": 1,
  "kind": "second-opinion-request",
  "id": "sop-12",
  "project": "harbor",
  "requester": "Finch",
  "reviewer": "Pebble",
  "created_at": "2026-01-15T10:00:00Z",
  "question": "Is the pilot plan ready to send to the volunteers?",
  "mode": "blind",
  "sources": [
    {"id": "plan", "locator": "artifacts/pilot-plan.md", "revision": "p3"},
    {"id": "rollout-decision", "locator": "decisions/rollout.json", "revision": "r2"}
  ],
  "shared_excerpts": [],
  "constraints": ["Read-only", "Answer only; do not consult another agent", "Publication is not authorized"],
  "route": "command",
  "operation_id": "op-sop-12"
}
```

```json
{
  "schema_version": 1,
  "kind": "second-opinion",
  "id": "sop-12-answer",
  "request_id": "sop-12",
  "reviewer": "Pebble",
  "route": "command",
  "received_at": "2026-01-15T10:04:00Z",
  "verdict": "mixed",
  "findings": [
    {"claim": "Pilot size", "position": "objects", "reason": "Plan lists 18 people; decision r2 allows 37.", "evidence": "rollout-decision r2: pilot_limit 37"},
    {"claim": "Consent step", "position": "supports", "reason": "Consent precedes the rehearsal.", "evidence": "plan p3, step 1"}
  ],
  "sources_read": [{"id": "plan", "observed_revision": "p3"}, {"id": "rollout-decision", "observed_revision": "r2"}],
  "response": "evidence/sop-12-answer.md",
  "limits": ["Could not open the volunteer list."]
}
```

The requester then re-reads decision r2, confirms the pilot-size finding, records the volunteer list as a limit it shares, and tells the user that the plan is ready apart from the pilot size, with a proposed correction.
