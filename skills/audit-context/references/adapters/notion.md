# Notion adapter

Use when setup selects Notion. This is connector guidance, not a bundled network driver. Tool names and schemas differ by client; discover the available tools and read their current documentation. Do not assume a particular provider's tools exist.

## Discover and map

1. Verify the selected root belongs to the intended workspace. Inspect existing pages/databases before creating anything.
2. Fetch each database and its data sources. A database ID, data-source ID, page ID and saved-view ID serve different purposes. Record their actual types and observed IDs; never infer one from another.
3. Fetch the live data-source schema. Map semantic roles, property names, relation targets and status options. Multiple logical roles can share one database with a type discriminator.
4. Discover a suitable saved view for complete enumeration and record its filters/sorts. Confirm it covers the intended population. A view named "Active" may hide relevant rows.
5. Read a known row and a scoped query. Record actual read/enumeration verification. Establish write verification separately using an authorized reversible write and read-back.

## Read reliably

Prefer structured row queries when supported. With SQL, fetch schemas first and use parameters for values; never guess column names. Some connectors throttle filtered requests even when their documentation describes rows mode as unrestricted. Respond to the actual error. A matching saved view with full pagination can provide a fallback; otherwise report unknown coverage.

Follow `has_more` and cursor fields until the intended population is exhausted. Validate unchanged filters across pages. Search results and query caps cannot prove absence. A materialized view is current only for its observed scope and time.

Do not assume Notion connector pagination supplies snapshot isolation. Track the full stable-ID/revision inventory and the observation interval; detect membership/status changes between reads. For an all-current claim, establish a consistent boundary through supported snapshot semantics, a verified quiescent window, or documented stable enumeration and inventory reconciliation. If that cannot be established, report coverage for the inspected population and leave overall membership coverage unknown.

Before relying on page text, inspect truncation and omitted-block metadata. Retrieve needed child blocks or narrow the claim. Permission-denied and unavailable results are not evidence of deletion. Preserve native links and identifiers rather than repeatedly copying whole source pages.

## Write and recover

Read the current page and the connector's formatting specification before editing. Prefer narrow edits. Preserve child-page/database blocks and unrelated content. Do not enable destructive replacement flags to force an update.

Use the core recoverable-write procedure. A page update plus a registry update is not assumed to be a transaction. Store operation metadata in an existing journal body if the schema has no operation field. Compare relevant content/revisions before shared edits and serialize or stop overlapping writers. An accepted write response without warnings can be useful evidence; verify saved semantics and related references using an authoritative returned representation or read-back.

Map unsupported lifecycle states into an existing state plus an explicit field or body note. Do not mutate schema just to match this package. No native "AI skill" flag is required.

## API users

If using the direct API, select a supported API version and follow the current official [data-source retrieval](https://developers.notion.com/reference/retrieve-a-data-source), [query](https://developers.notion.com/reference/query-a-data-source), and [pagination](https://developers.notion.com/reference/intro) documentation. Use the client's secure connection or environment, never credentials in the config or skill files. MCP-specific Markdown and query envelopes are not direct API formats.
