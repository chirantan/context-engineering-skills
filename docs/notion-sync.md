# Syncing the source decisions

Notion is the source of truth for this project's design decisions. This public record contains generalized decisions only. Source locators, agent names from the deployment and workspace configuration stay private.

## Last reviewed and synced position

Read all ten entries for **Monday 7 December 2026**, in their numbered order, in **Bot Team Decision Log (trail for Codex)**, and read **Bot Operating System v1 (design)**. This package revision reflects the applicable decisions through **entry 10, “Registry and owner property renamed,” 22:40 CET (Europe/Berlin), approximate**. The source labels these times approximate; entry order, not invented timestamp precision, resolves the sequence.

| Entry | Approximate CET time | Applied disposition |
| --- | --- | --- |
| 1 | 22:04 | Project group channels remain in the private design; excluded from this package change. |
| 2 | 22:05 | Competitive comparison remains in Notion; excluded. |
| 3 | 22:17 | Portable session journaling retained; mutable per-session rows become appended checkpoints in the unified log under entry 8. |
| 4 | 22:22 | Avoid all-to-all reads and overlapping writers. Entry 8 supplies the final catch-up pattern, replacing the proposed separate team status trail. |
| 5 | 22:24 | Directed attention retained through relevance tags; the proposed standup and direct-message transport are excluded. |
| 6 | 22:28 | Standup remains dropped. Entry 8 replaces separate achievement trails with a type-filtered view. |
| 7 | 22:29 | Include routine runs and derive relevance from registry purposes. The separate event bus is superseded by entry 8. |
| 8 | 22:31 | One log, five entry types, filtered wake catch-up and private read markers. Reuse existing trails instead of adding notification records. |
| 9 | 22:34 | Platform-neutral contracts, named agents and portable routine data. Deployment-specific details remain private. |
| 10 | 22:40 | Use Agent Registry and owner agent terminology; historical entries retain their original meaning. |

The owner's explicit implementation instructions settle two remaining design choices: separate private configuration/logs per workspace, and no direct messaging beyond tagged log entries, including no urgent-message exception. The owner further clarified that attention must reuse the work trail itself; an `event` is not a duplicate notification for each work or routine record. The design page still contains older direct-message and queue proposals, which do not override these instructions. No queue scheduler, group channel or new skill is introduced.

This is a package sync, not a claim that the unified store has been deployed in Notion. The source describes it as planned. Existing live journals remain in place until their owner authorizes and verifies a cutover. No private workspace configuration is committed.

## Sync the next entries

1. Resolve the decision log and design from private workspace configuration or owner-supplied links. Use the connected Notion tools; if access is incomplete, report that dependency. An authorized browser read is a fallback, not proof that the connector has access. Never infer unseen entries from a summary.
2. Locate the checkpoint above, read subsequent entries in source order, and inspect explicit corrections/supersession. The log places newer days first but orders entries within each day chronologically. If the source moves into the unified store, follow its verified canonical route to `Type = decision`; preserve the old checkpoint mapping privately.
3. Reconcile the current design with the decision trail and the owner's task scope. Record the disposition of each entry, including deliberate exclusions. Do not copy deployment details or treat design-only proposals as deployed behavior.
4. Extend the existing shared model, adapter guidance and skills. The work/routine entry itself carries relevance tags. Keep corrections append-only, saved-view filters scoped, and last-read boundaries recoverable. Keep business and personal mappings separate.
5. Rebuild generated references and archives, run the tests and `scripts/build.py --check`, and inspect the diff for private URLs, identifiers, email addresses, names and configuration. If counted source text changes, regenerate the synthetic startup measurement and update its claims while retaining the preceding result.
6. Advance this public checkpoint only through entries actually read and reflected or explicitly excluded. Record the source date, entry number/title and timestamp precision without private locators. Commit to a branch and open a reviewable PR; a sync does not itself authorize a merge, live migration or scheduler installation.
