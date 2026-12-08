# Operating principles

Leave Work Verifiable is version 1.0.1; the other four principles remain version 1.0.0. The new revision requires an exact-source recheck before reporting missing evidence or a mismatch. Earlier definitions remain in version history and the evidence identifies the version tested. These principles codify a working practice; they are not claims about perfect historical compliance.

| Principle | Trigger |
| --- | --- |
| [Consult Current Sources](principles/principle-consult-current-sources.md) | Establish what currently governs project work when resuming, using memory, or depending on a summary that may be stale. |
| [Preserve Decisions and Scope](principles/principle-preserve-decisions-and-scope.md) | Carry approved choices and their remaining scope through revisions, summaries and handoffs without turning proposals into decisions. |
| [Surface Conflicts](principles/principle-surface-conflicts.md) | Resolve competing project sources, plans or concurrent edits using scope and authority; expose unresolved conflicts before dependent work proceeds. |
| [Make Uncertainty Actionable](principles/principle-make-uncertainty-actionable.md) | Turn missing evidence, hypotheses, failed access and incomplete checks into specific next actions without overstating readiness or stopping unrelated work. |
| [Leave Work Verifiable](principles/principle-leave-work-verifiable.md) | Produce reviewable artifacts, evidence and recoverable handoffs after material progress, before interruption, or when another agent will verify the work. |

Stable principle IDs are the skill names without the `principle-` prefix: `consult-current-sources`, `preserve-decisions-and-scope`, `surface-conflicts`, `make-uncertainty-actionable`, and `leave-work-verifiable`.

Use the smallest relevant set. Record `id`, `version`, and a concrete `application` in the handoff for each principle that governed the work. “All principles applied” without an observable action is not evidence.

Project-specific principles can live in an optional `principles` role in the configured store, or in a registered artifact. Preserve their identity, version, scope and source; load applicable rules through that route. Do not copy domain-specific program rules into the portable defaults. A principle does not override the current user's scope, runtime permissions or instruction hierarchy.

Updates require a new version and a stated behavior change. A receiver with a different version reads the pinned definition or records the compatibility gap before depending on it. No silent replacement of a prior version's meaning.
