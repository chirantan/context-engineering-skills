# Notion adapter

Use when setup selects Notion. This is connector guidance, not a bundled network driver. Tool names and schemas differ by client; discover the available tools and read their current documentation. Do not assume a particular provider's tools exist.

## Discover and map

1. Verify the selected root belongs to the intended workspace. Inspect existing pages/databases before creating anything.
2. Fetch each database and its data sources. A database ID, data-source ID, page ID and saved-view ID serve different purposes. Record their actual types and observed IDs; never infer one from another.
3. Fetch the live data-source schema. Map semantic roles, property names, relation targets and status options. Multiple logical roles can share one database with a type discriminator.
4. Discover a suitable saved view for complete enumeration and record its filters/sorts. Confirm it covers the intended population. A view named "Active" may hide relevant rows.
5. Read a known row and a scoped query. Record actual read/enumeration verification. Establish write verification separately using an authorized reversible write and read-back.

## Read reliably

### One database, several saved views

Map the unified log to one existing or explicitly authorized Notion database per workspace. Use properties for Who (agent name), What (one-line title plus an evidence link in the body or a link property), When (date with time and zone), Type (select: `work`, `routine`, `decision`, `event`, `achievement`), and Relevance tags (agent-name multi-select or relation to the Agent Registry). Map the journal, decision and event roles to that same data source. Use page identity plus operation identity for reconciliation; record the store's creation time/cursor separately when needed for reliable catch-up. Do not change published rows to send a nudge: attach tags when appending the work entry, or append a linked correction if its routing changes later.

Save views per agent and per type. An agent's catch-up view filters Relevance tags to that agent and the unread interval; an achievement view filters Type to `achievement`. All views expose the same records, including session checkpoints and routine runs. They do not create an event bus or duplicate trails. The Agent Registry supplies purposes and routing; a tag or filtered view is not a permission boundary.

Prefer saved views for wake-time catch-up because Notion query allowances are limited and vary by connector/plan. Verify the actual filters, ordering and complete page metadata, not just the view title. A tag-only view sorted newest first is insufficient by itself: combine it with the private last-read marker, a fixed scan boundary and verified pagination. If the connector cannot constrain or resume the unread slice, report that setup limitation instead of loading the whole trail. Keep the marker unchanged on quota exhaustion or incomplete coverage. One logical catch-up can require multiple page requests; never call a capped first page complete. A last-read marker reduces the slice but does not bypass a connector's query allowance.

Without a local configuration file, as in a chat app, keep each agent's last-read marker on a page or row that agent owns in the selected workspace, and name its locator in the settings block the user keeps in the client's project instructions.

Only the named writer appends an entry. Preserve corrections and checkpoint transitions as new rows linked to earlier rows. When a handoff requires a receiver receipt/backlink, append the receiving record and relationship rather than editing the sender's log row. Use the existing recoverable-write procedure to verify both ends.

### Other scoped reads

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
