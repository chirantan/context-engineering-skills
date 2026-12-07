# Choose and verify a context store

Run once per project, or when the configuration is incomplete, a locator no longer resolves, or the user changes stores. Reuse an existing verified setup; do not ask the same preference again.

A read-only request permits inspecting or proposing setup; it does not authorize creating configuration files or store records. Use an in-memory mapping and report pending setup until persistence is authorized.

## 1. Choose

If the user has not selected a store, ask one short question with these choices:

- **Notion:** use existing pages and databases through an available connector.
- **Local Markdown/JSON:** use files in an explicit project directory, optionally versioned with Git.
- **Existing other store:** map its capabilities through a custom adapter before using it.

Ask for the destination only if it cannot be discovered within the authorized project. Do not select a global workspace merely because a connector is available. If the connector is missing, retain a pending setup and explain the required connection; do not silently switch providers or ask for credentials in chat.

## 2. Map existing structure

Read only the chosen adapter:

- [Notion](adapters/notion.md)
- [Markdown/JSON](adapters/markdown.md)
- [Custom store contract](adapters/custom.md)

Inspect the existing root and schema before proposing additions. Map logical roles from the [record model](model.md) to actual locations, property names and statuses. Roles may be sections, collections or typed records in one table. Preserve existing naming and history. Do not create duplicate stores for a preferred schema.

Minimum for resume: artifacts, registry, decisions and journal. Preservation also needs events; full integrity recording also needs findings and health. An unconfigured optional projects/tasks/state role is not automatically a defect. If a necessary role is unavailable, state the reduced capability and return a proposal or partial result rather than fabricating a mapping.

If no authorized project directory or explicit config path is available, retain pending setup in the response. Do not select an arbitrary directory to persist it.

The local config contains:

```json
{
  "schema_version": 1,
  "workspace_id": "example-project",
  "store": {"kind": "markdown", "root": "./context"},
  "mode": "read-only",
  "roles": {},
  "verification": {"read": "untested", "enumerate": "untested", "write": "untested", "evidence": []},
  "policy": {"repair": "propose", "candidate_limit": 5, "context_char_budget": 12000}
}
```

Each role entry has a `locator`, optional `fields` mapping semantic names to real names, and optional `statuses` mapping semantic states to supported values. For local storage, a relative `store.root` resolves from the config file's directory; relative role locators resolve from that storage root. The helper resolves a local `--root` from the command's current directory into an absolute path, avoiding ambiguity. The custom store additionally needs `store.adapter` pointing to its adapter document (relative to the config file when not absolute).

No credentials belong in this file. Keep workspace IDs and private locators out of public packages. `mode` and `policy` describe requested operation; neither supplies authorization. Defaults are starting suggestions, not limits that allow dropping binding instructions.

## 3. Verify with the least mutation needed

Read a known source and confirm its workspace identity. Query or enumerate a small scoped population and inspect pagination. Record evidence with an observation time and what was checked. Mark only demonstrated operations as `pass`; use `unsupported` or `untested` for the others.

For read-only use, no write probe is needed. When setup includes authorization to write, choose an agreed scratch location or the first real reversible write, save a harmless uniquely identified record, retrieve it, and verify its content. Do not delete the probe without deletion authority. A successful read does not prove write access. Never claim transactional or conditional-write support because the service is a database.

## 4. Save and explain

Save `.context-engineering/config.json` under the project, or the explicit config path. The optional helper is `scripts/configure.py` in the installed skill; `init` never overwrites an existing file or writes remotely. `validate` checks structure only. `validate --ready resume|preserve|audit` also checks required mappings and recorded read/enumeration verification; it still cannot prove live access or authorize mutation.

The helper rejects symlinked destination components. Select the intended real directory explicitly if an alias is intentional. Run configuration setup with one writer; its path preflight is not a filesystem sandbox or an interprocess lock.

Return the chosen store, mapped roles, observed capabilities, unresolved setup items and next action. If reconfiguring, keep a backup and reconcile destinations before moving any records. Existing histories are never migrated by implication.

## 5. Activate participating clients

Map optional project principles to their owning source. Confirm every participating client uses the same workspace identity and shared destination; an identical folder name on two machines is insufficient. Install the project-work entry point and add a small project instruction to invoke it for substantive work. Client-specific discovery instructions live in the package client guides. Run a fresh receiver session and observe source retrieval plus a real receipt before claiming continuity works. Installation alone does not prove activation.
