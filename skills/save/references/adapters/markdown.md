# Local Markdown/JSON adapter

Use an explicit project directory. Verify the real path and keep all mutations inside it; resolve symlinks before writing. Absolute paths in a private config are acceptable but must not enter a public package.

Reuse existing files. For an empty authorized destination, a minimal layout is:

```text
context/
  artifacts/
  journal/
  registry.json
  decisions.json
  events.jsonl
  findings.jsonl
  health.json
```

Files may start as empty arrays/collections only when setup authorizes their creation. Omit optional files until needed. Markdown records use a small metadata block with stable ID, scope, status, sources and revision followed by prose. JSON records can use the examples directly. A registry entry points to the relative path and stable artifact ID.

Enumerate the complete relevant directory/list for absence and uniqueness checks. Exclude archives only when the declared check does. Read errors, malformed JSON, untracked files and escaping symlinks are visible findings, not empty results.

Use ordinary filesystem tools; no storage daemon is required. Before a write, compare a content hash/revision. Write a temporary file in the same directory and atomically replace one file where supported. This does not make multiple files transactional. Serialize writers with an available lock or a single-writer process; if ownership is uncertain, stop overlapping writes and retain each delta.

Append-only JSONL still needs writer coordination. Record operation IDs and per-step completion in the journal so interrupted multi-file work can resume. On an ambiguous operation, inspect the existing files before retrying. Never repair malformed evidence by silently discarding lines.

Git can preserve provenance when the user chooses it. Do not initialize a repository, commit unrelated files, push or publish merely because this adapter is selected.
