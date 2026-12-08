# What supports the warm-start claim

A warm start means a new conversation can identify the governing decision and the next unfinished action from stored evidence. It does not mean every open agent is continuously synchronized.

## Evidence at different levels

| Evidence | What it supports | What it cannot establish |
| --- | --- | --- |
| Creator's experience with the Notion system | The reported observation that agents consistently picked up preceding work in that setup | A universal guarantee or a measured handoff success rate |
| Seventeen behavioral scenarios | Specific behaviors such as rejecting a stale summary, retaining binding constraints and recovering interrupted writes | Production performance or reliability across Claude, Codex and other providers |
| Interrupted two-client trial | Local catch-up recovery, review and return through a shared tagged log, with initial failures preserved | Live Notion behavior, production reliability or cost savings |
| Startup text measurement below | The amount of text in two explicitly defined payloads, including skill overhead | Model comprehension, optimal retrieval, end-to-end token spend or lower bills |

The general mechanism is selective retrieval: keep references to durable evidence and load relevant content when work requires it. Anthropic describes this approach alongside durable notes in its [context engineering guidance](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents). That guidance supports the design rationale; it does not validate this package's results.

## The reproducible token experiment

The synthetic Harbor fixture contains eight current records, including a stale summary, its superseded decision, the approved replacement and a plan awaiting a recovery checklist. The binding record has eight explicit constraints. We hold that task fixed and add 0, 10 or 50 archived notes about unrelated, completed work. Those notes are generated from four disclosed templates, so this is a controlled illustration rather than a sample of production projects.

We count two assembled text payloads using [OpenAI's tiktoken](https://github.com/openai/tiktoken) version 0.14.0:

- **Full replay:** the request and all project records, including the archive. It receives no skill instructions.
- **Routed startup:** the same request and all eight current records, plus the complete resume skill, shared record model, chosen local adapter and fixture configuration. Archived notes stay out of this payload.

Both arms preserve the current records verbatim. Routing is fixed by the fixture author. No agent selected records or answered the task during this measurement. The script checks required record identities, their declared dependencies and the presence of all eight constraints. These are structural checks, not a comprehension score.

| Encoding | Archived notes | Full replay tokens | Routed startup tokens | Reduction versus replay |
| --- | ---: | ---: | ---: | ---: |
| o200k_base | 0 | 829 | 5,021 | -505.67% |
| o200k_base | 10 | 2,519 | 5,021 | -99.33% |
| o200k_base | 50 | 9,249 | 5,021 | +45.71% |
| cl100k_base | 0 | 830 | 5,040 | -507.23% |
| cl100k_base | 10 | 2,525 | 5,040 | -99.60% |
| cl100k_base | 50 | 9,275 | 5,040 | +45.66% |

A negative reduction means the skills' instruction overhead made the routed payload larger. At 50 archived notes, the `o200k_base` result is 9,249 → 5,021 tokens, a 45.7% reduction. At zero notes, it is 829 → 5,021. Both results belong in the claim.

The routed `o200k_base` payload contains 829 tokens of request and current records, 4,088 tokens of protocol text, and 104 tokens of fixture configuration. Its size stays constant here because the task and applicable evidence stay constant. Real work can require older sources, new constraints or several retrieval rounds.

This supports keeping unrelated history out of startup for an established project. It does not show that these skills beat another retrieval system. The replay baseline is deliberately simple. The named encodings are not measurements of Claude's tokenizer.

### Costs excluded from this measurement

This measurement covers the resume path only. The project-work router, selected principles and handoff processing are excluded, so it is not an end-to-end budget for the complete package. Initial setup and schema discovery are excluded. So are host instructions, tool schemas and response wrappers, repeated tool turns, outputs, reasoning and preservation writes. Caching and provider billing rules are not modeled. A lower text count here is not a measured reduction in a full session's token usage or cost.

### Reproduce it

From the package root, use an isolated Python environment:

```sh
python3 -m venv .venv-measure
.venv-measure/bin/python -m pip install tiktoken==0.14.0
.venv-measure/bin/python evals/measure_startup.py --check
```

The first tokenizer load may download encoding data. The measurement itself makes no model API call. Use `--export ./startup-payloads` with a directory that does not yet exist to inspect the exact 50-note payloads. Omit `--check` only when intentionally regenerating the recorded result after source changes.

[Fixture](../evals/fixtures/startup.json) · [Measurement script](../evals/measure_startup.py) · [Raw counts and input hashes](../evals/results/startup-tokens.json)

These counts use the current `resume-context` entry point and the enlarged shared model. The [pre-rename measurement](../evals/results/startup-tokens-before-rename.json) and [pre-unified-log measurement](../evals/results/startup-tokens-before-unified-log.json) preserve earlier counts and source hashes. The [pre-catch-up-trial measurement](../evals/results/startup-tokens-before-catch-up.json) preserves the counts before the marker-isolation clarification. The [pre-automatic-activation measurement](../evals/results/startup-tokens-before-automatic.json) preserves the counts before complete chat configuration was added to the resume instruction. The fixture still uses its original record mapping; it measures the full instruction text but does not exercise the new log, saved-view filtering, registry routing or read-marker persistence. A team catch-up benchmark is still needed.

## Behavioral evidence behind the use cases

| Use case | Existing evidence |
| --- | --- |
| Resume from the governing decision despite a newer stale summary | [R1 response](../evals/results/resume-project-work.json) |
| Keep all eight binding constraints under a small retrieval budget | [R3 response](../evals/results/resume-project-work.json) |
| Surface a conflicting authority or a link to the wrong artifact | [A2 and A5](../evals/results/audit-context-integrity-regression.json) |
| Preserve a hypothesis alongside disconfirming evidence | [P4 output records](../evals/results/preserve-project-knowledge.json) |
| Reconcile an ambiguous save and preserve a concurrent owner constraint | [P1 and P5 executed trials](../evals/results/preserve-final-store.json) |

The independent runners used one agent per skill, with targeted reruns after fixes. P1 and P5 exercised actual writes through an isolated fault-injection CLI. The other cases used supplied context and output records. [Full test report](test-results.md).

## Actual runtime evidence is separate

The earlier project-work extension includes a successful live Codex sender and fresh Codex receiver control; its Claude leg stopped at authentication. The later interrupted catch-up trial ran actual Codex and Claude sessions and preserved the defects it exposed. The [current test report](test-results.md) separates these runs and their limits. The fixed 5,021-token resume payload is not their measured cost. There is no matched no-skill runtime baseline, so no production efficiency claim follows.

## Evidence to collect next

For live-store validation beyond the local fixture, have one configured agent complete a real work segment and a fresh agent in another provider resume from the shared store without the old transcript. Check the governing decision, every binding constraint, artifact revision and unfinished step. Repeat in both directions and record failures as well as successes.

For production efficiency, compare equivalent tasks using the existing workflow and the skills, across projects with different history sizes. Record total input/output usage and retrieval turns, including setup and preservation. Check task correctness and ask how often the user had to repeat context. Keep pricing and caching effects separate from token counts. Those observations could support a broader savings or reliability claim; the current experiment cannot.
