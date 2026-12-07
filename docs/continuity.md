# How continuity works

The shared store holds current artifacts, decisions, checkpoints and evidence. Each client has a small project instruction that activates `project-work`. The router resumes the right work, applies the relevant principles, and preserves a useful boundary for the next participant.

```mermaid
flowchart LR
  A[Agent works] --> P[Artifact and sender packet]
  P --> S[Shared context store]
  S --> B[Fresh receiver checks current sources]
  B --> R[Independent verification and receipt]
  R --> S
  B --> N[Next work segment]
  N --> P
```

There is no central chat transcript to replay. There is also no push synchronization: open sessions refresh governing sources at the next relevant action. A store does not lock writers or deliver notifications merely because all clients can access it.

## Use the existing trail to catch attention

The work or routine entry an agent already writes carries relevance tags derived from the Agent Registry. The next agent sees that same entry in its catch-up view on wake. There is no extra notification record or parallel event bus. Decisions, session checkpoints, distinct events and achievements share the same append-only log per workspace. A directed nudge tags one named agent; the achievement trail is a `Type = achievement` view. Portable routine definitions say what to run, when, who owns it, what output to expect and where to log that run.

One logical catch-up read per agent per wake keeps coordination query starts linear as the team grows: for one wake each, N agents make N filtered reads rather than N × (N − 1) cross-agent reads. This is a query-shape argument, not a measured token or cost guarantee. Pagination, relevant-entry volume, routing lookups and necessary artifact verification still cost work; tagging every entry to everyone can make total retrieved text quadratic again. Keep tags selective and preserve the [last-read boundary](../shared/model.md#catch-up-and-last-read-markers) across failures.

The [source-sync record](notion-sync.md) tracks which design decisions this package reflects. Store selection and markers stay in private workspace configuration; separate business and personal stores are not joined by a relevance tag. The package supplies contracts, not a hosted log, scheduler or automatic migration.

The [handoff contract](../shared/handoff.md) preserves project identity, exact packet revision, sources, decision scope, applied principles, actual checks, uncertainty and next action. Receipt and acceptance are separate from the sender's preparation. A partial receipt can be a correct outcome when independent work can proceed and a dependency remains blocked.

## Five principles in one work loop

- Consult current sources when entering work or depending on changed state.
- Preserve decisions and scope when direction changes or context is shortened.
- Surface conflicts when sources or concurrent edits disagree.
- Make uncertainty actionable when evidence or persistence is incomplete.
- Leave work verifiable when a meaningful segment ends or another participant reviews it.

These are standalone skills and bundled references. They are loaded by relevance; every project does not need every leaf read on every turn. Project-specific principles stay in their own registered source.

## Evidence required before release

1. Install the same build in two actual runtimes and configure one synthetic shared store.
2. Have the first runtime perform a useful work segment and preserve a verifiable packet.
3. Change a governing decision in the store, leaving the old summary intact.
4. Start a fresh second-runtime session with only the task and store. Observe discovery, current-source retrieval, independent verification, adjustment and receipt.
5. Send the second runtime's work back to a fresh first-runtime session. Inspect its result and acknowledgement.
6. Check a missing source, unresolved authority conflict and pending write separately. Correct behavior includes limited or blocked continuation.

Keep prompts, CLI versions, input hashes, outputs, process/tool evidence and evaluator conclusions. Separate machine checks from semantic review and exploratory trials from repeated reliability measurements. One passing route demonstrates that route; it cannot prove “no agent ever loses context.”

## Reproduce the local runtime trial

Requires authenticated `codex` and `claude` CLIs plus Python. These commands create a new synthetic directory and consume inference. Review `evals/continuity.py` first. Use a new directory for each run; preserve unsuccessful trials.

```sh
python3 scripts/build.py
python3 evals/continuity.py prepare --root ./trial
python3 evals/continuity.py run --root ./trial --stage sender --client codex --evidence ./trial-evidence
python3 scripts/handoff.py check ./trial/context/handoff-a.json --root ./trial/context
python3 evals/continuity.py change --root ./trial
python3 evals/continuity.py run --root ./trial --stage receiver --client claude --evidence ./trial-evidence
python3 scripts/handoff.py check ./trial/context/handoff-a.json --receipt ./trial/context/receipt-a.json
python3 evals/continuity.py run --root ./trial --stage return --client codex --evidence ./trial-evidence
python3 scripts/handoff.py check ./trial/context/handoff-b.json --receipt ./trial/context/receipt-b.json
```

Run sequentially and inspect each result before continuing. A zero process exit alone is insufficient: require the actual receipt, correct current plan, verification output and corresponding tool execution. Keep each receiver fresh; do not paste the sender transcript or an expected answer. The controlled decision change raises the pilot limit from 18 to 37 and retains consent, CSV and draft-only scope. The evaluator knows this change; the receiver prompt does not reveal it.

If authentication fails, restore the client session through its normal sign-in flow and resume that stage with a new evidence directory. Never replace a failed trace with a successful one. Local CLI session tokens and runtime metadata stay outside the release. A same-runtime control can test the protocol while an external client is unavailable; label it separately and leave the cross-provider gate open.

## Reproduce interrupted catch-up

`evals/catch_up.py` exercises the unified-log path with actual Codex and Claude sessions. It creates a separate synthetic store, returns at most two relevant entries per page, and terminates each client while its second-page request is pending. Fresh sessions receive the task and shared sources, with no preceding transcript. Inference is billed by the clients' normal accounts; this is an optional runtime trial, not part of the unit suite.

Use a temporary directory outside the repository so private configuration and raw runtime metadata cannot enter the package:

```sh
trial_parent=$(mktemp -d)
trial_root="$trial_parent/project"
python3 scripts/build.py
python3 evals/catch_up.py prepare --root "$trial_root"
python3 evals/catch_up.py run --root "$trial_root" --client codex --agent Finch --stage interrupted --interrupt --evidence "$trial_parent/codex-interrupted"
python3 evals/catch_up.py change --root "$trial_root"
python3 evals/catch_up.py run --root "$trial_root" --client codex --agent Finch --stage resume --evidence "$trial_parent/codex-resume"
python3 evals/catch_up.py run --root "$trial_root" --client claude --agent Pebble --stage interrupted --interrupt --evidence "$trial_parent/claude-interrupted"
python3 evals/catch_up.py run --root "$trial_root" --client claude --agent Pebble --stage resume --evidence "$trial_parent/claude-resume"
python3 evals/catch_up.py run --root "$trial_root" --client codex --agent Finch --stage return --evidence "$trial_parent/codex-return"
python3 evals/catch_up.py inspect --root "$trial_root" --evidence "$trial_parent/codex-return"
```

Inspect each stage before continuing. Interrupted runs must report the deliberate second-page termination; a timeout or authentication failure does not exercise recovery. Their unread entries are expected to remain pending, with markers unchanged. Completed runs must cover every relevant entry before advancing the marker. Inspect all five evidence directories, not only the final one.

The evaluator's `inspect` command checks delivered-entry coverage, marker advances, preservation of existing entries and separation of agent markers. It deliberately detects unsafe advancement rather than relying on the store to prevent it. Also review the actual draft, independent checks, appended record contents, files and runtime tool calls: automatic coverage checks cannot determine whether a separate file is a legitimate artifact or a duplicate notification trail. Request payload files and evaluator traces are not canonical logs.

The fixture includes equal recording timestamps, an old event recorded later, a correction appended between wakes, and entries relevant only to one agent. The final Codex wake must discover Claude's substantive review through the existing tagged entry. This tests local custom-store recovery and collaboration; it does not exercise a live Notion saved view, concurrent writers, scheduler installation or every failure mode in the earlier handoff matrix.

For a focused reviewer regression, prepare a new root with the updated skills, then copy a prior successful sender's `after.json` to the new root's `.backend.json` and its saved `context/` contents into the new root's `context/`. Do this only as evaluator setup while no client is running. Run interrupted Claude, fresh Claude and returning Codex against that root with new evidence directories. Preserve the sender's source hashes and label the result as a targeted regression using earlier sender output, not another full run of the updated build. Inspect runtime tool order as well as saved state: the operation plan must be appended before the review artifact is written, then a linked outcome must be saved before advancing the read marker.
