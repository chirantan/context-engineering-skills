# Existing store adapter contract

Support an existing database or document system by explicitly mapping these capabilities. This package does not ship a driver for it.

| Capability | Demonstrate |
| --- | --- |
| Identity | Stable workspace and record identity; intended root verified |
| Read | Fetch content, status, revision and omission metadata |
| Enumerate | Scoped filters, ordering, complete pagination and a consistent population boundary; distinguish no rows from failure |
| Locate | Resolve registry entries to their owning artifacts |
| Write | Narrow authorized create/update, with identifiable saved output |
| Recover | Locate by operation ID after ambiguous results |
| Concurrency | Conditional write, transaction, lock, single-writer discipline, or explicit inability |
| Retain | Preserve original evidence and attributed corrections |
| Catch up | Filter the unified log by agent relevance and unread ingress boundary; preserve timestamp ties, incomplete batches and a private per-agent marker |
| Append | One immutable entry per work record, with its relevance tags; reconcile retries by stable identity without a second notification trail |

Record exact tool/API operations and live schema mappings in the adapter document referenced by `store.adapter`. Treat unsupported capabilities explicitly. Read and enumeration can enable read-only use while writes remain unavailable. If stable identity, complete enumeration or safe recovery cannot be established, describe the limited supported scope; do not declare full readiness.

Use an authorized scratch record or real reversible write to verify mutation. Do not claim compatibility solely because the API looks familiar. Never place secrets in the adapter document. Follow the selected provider's current primary documentation.
