# Local Markdown/JSON adapter

Use an explicit project directory. Verify the real path and keep all mutations inside it; resolve symlinks before writing. Absolute paths in a private config are acceptable but must not enter a public package.

Reuse existing files. For an empty authorized destination, a minimal layout is:

```text
context/
  artifacts/
  log/
  registry.json
  agents.json
  routines.json
  findings.jsonl
  health.json
```

Files may start as empty arrays/collections only when setup authorizes their creation. Omit optional files until needed. Markdown records use a small metadata block with stable ID, scope, status, sources and revision followed by prose. JSON records can use the examples directly. A registry entry points to the relative path and stable artifact ID.

Use `log/` as one logical append-only collection: one immutable Markdown or JSON file per entry, created exclusively under a stable entry identity. Journal, decision, event and achievement views filter that same collection; a work entry's relevance tags also serve as its nudge. Existing separate journals and decision/event files stay mapped until an authorized cutover; do not copy every update into both layouts. The Agent Registry and routine definitions can be existing registered artifacts instead of these example files.

Catch-up needs a verified append-order cursor or creation index and a scoped tag filter. Ordinary file modification times are not a reliable ingress clock when files can be copied or restored. Use a single append coordinator/lock with durable ordering if the filesystem supplies no suitable index; otherwise report that reliable incremental catch-up is not configured. Do not silently scan every agent's files as the normal wake protocol. Keep each agent's marker under its private configuration directory and use atomic replacement plus conditional/serialized updates for that marker. If sharing Git across hosts, fetch/availability and ordering need their own verification; a local file write is not delivery to another host.

Enumerate the complete relevant directory/list for absence and uniqueness checks. Exclude archives only when the declared check does. Read errors, malformed JSON, untracked files and escaping symlinks are visible findings, not empty results.

Use ordinary filesystem tools; no storage daemon is required. For mutable artifacts, compare a content hash/revision before writing. Write a temporary file in the same directory and atomically replace one file where supported. Never replace a published log entry; append its successor. This does not make multiple files transactional. Serialize writers with an available lock or a single-writer process; if ownership is uncertain, stop overlapping writes and retain each delta.

Append-only JSONL still needs writer coordination. Record operation IDs and per-step completion in the journal so interrupted multi-file work can resume. On an ambiguous operation, inspect the existing files before retrying. Never repair malformed evidence by silently discarding lines.

Git can preserve provenance when the user chooses it. Do not initialize a repository, commit unrelated files, push or publish merely because this adapter is selected.
