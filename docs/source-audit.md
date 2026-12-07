# Source audit and design consequences

Audited 7 December 2026 before implementation. This public report omits private sources, identifiers and business content.

The source system uses a shared context store with separate working records, events, decisions, reusable artifacts, a registry and derived current state. The audit enumerated 90 registered canonical targets, 113 decisions and 654 events. All registered targets resolved; all 15 recent decision events had corresponding decision records, including superseded decisions.

The audit found and corrected operational ambiguity around nontransactional writes, stale budget requirements, scoped authority, partial audit coverage and timestamp-only freshness. Relevant source protocol changes were read back.

| Finding | Requirement for the extracted skills |
| --- | --- |
| A related write can succeed before its registry update fails | Durable operation ID, completed steps, reconciliation before retry, explicit pending state |
| A timeout does not reveal whether creation succeeded | Search by operation ID before any retry; bounded recovery |
| Concurrent sessions can overwrite summaries | Compare versions or fingerprints; preserve both deltas and stop dependent writes on conflict |
| A date can look current while omitting a decision | Track incorporated source IDs/revisions; distinguish date-only precision |
| Capped queries can look like complete populations | Record filters, scope, pagination and unknown checks |
| Tool descriptions can overstate quota workarounds | Detect actual errors; use equivalent supported queries or report incomplete coverage |
| Older architecture can contradict scoped policy | Source authority and supersession are explicit; timestamps alone do not decide |
| Retrieval caps can discard binding constraints | Preserve all applicable constraints; narrow unrelated context first |
| Concurrent changes can skip records across apparently complete pages | Establish a consistent population boundary or mark membership coverage unknown; counts alone are insufficient |
| A configuration file can be mistaken for permission | Setup verification and action authorization remain separate |

Known business-content issues and historical evidence gaps remain in the private source workspace. They are not represented as a clean audit or copied into the package. Registry resolution does not prove every claim correct or every unregistered document absent.

No backend read snapshot was available. The enumerations are observed populations during the audit interval, not a proof of instantaneous cross-store consistency. Independent testing exposed the pagination-consistency gap; the source protocol and health disclosure were subsequently strengthened as well as the extracted skill.

Release validation must include behavioral scenarios for these failure modes. Structural checks alone cannot establish skill quality.
