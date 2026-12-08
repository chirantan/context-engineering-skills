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

For shared-log coordination, add `log` and `agents` mappings; `agents` points to the Agent Registry, while `registry` still locates artifacts. Map `journal`, `decisions` and `events` to the same locator as `log`, using Type to select their records. Optional `routines` points to definitions, which may instead be registered artifacts. Reuse an existing trail and authorize any migration before redirecting writes. The helper does not migrate historical records.

If no authorized project directory is available, use the chat configuration route in step 4. Until that configuration has an authorized durable home, retain pending setup in the response. Do not select an arbitrary directory to persist it.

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

For a configured unified log, add a private `catch_up.agents` map keyed by declared agent name. Each entry has `marker` (locator of its persisted read boundary) and optional `view` (saved filtered-view locator). For example, `{"catch_up":{"agents":{"Finch":{"marker":"markers/finch.json"},"Pebble":{"marker":"markers/pebble.json"}}}}` uses fictional names. Select the current runtime's declared agent; do not borrow another name's settings when it is missing. A local marker path resolves from the config file's directory; remote locators must resolve in the selected workspace. Bind the marker itself to the workspace, log and agent before using it. It records ingress position and tie identities, not merely the last session's wall-clock end. A saved view supplies filtering; it still needs a durable read boundary. Separate agents have separate markers, and overlapping sessions of one agent must serialize marker updates or use conditional writes.

Maintain a private `.context-engineering/config.json` per workspace, including separate business and personal roots. Never commit configs or marker files. Reusing the same schema does not authorize an agent to read the other workspace. Structure validation checks mappings; live source identity, actual view filters and cursor semantics must be verified through the adapter.

## 3. Verify with the least mutation needed

Read a known source and confirm its workspace identity. Query or enumerate a small scoped population and inspect pagination. Record evidence with an observation time and what was checked. Mark only demonstrated operations as `pass`; use `unsupported` or `untested` for the others.

For read-only use, no write probe is needed. When setup includes authorization to write, choose an agreed scratch location or the first real reversible write, save a harmless uniquely identified record, retrieve it, and verify its content. Do not delete the probe without deletion authority. A successful read does not prove write access. Never claim transactional or conditional-write support because the service is a database.

## 4. Save and explain

Save `.context-engineering/config.json` under the project, or the explicit config path.

In a chat app, or any client without an authorized project directory, preserve the **complete resolved configuration**. It has the same schema and meaning as the local JSON: workspace identity, store and adapter, mode, every mapped role (including the artifact registry, which differs from the Agent Registry), field/status mappings, verification evidence, policy, and this agent's catch-up marker/view locators. Retain configured optional roles too. A short list of database links is not an equivalent configuration.

Return the full configuration for the user to put in private project instructions, or, when authorized, save it in one private configuration record in the selected store and verify the saved content. The project instructions can then contain its locator and this client's declared agent name. On later runs, load that exact configuration; do not repeat store selection or schema discovery unless it is missing, invalid or changed. Keep each agent's marker in the store itself. A locator does not grant access: verify this client's access and record any remaining setup dependency. Never put credentials or private configuration in the public package.

The optional helper is `scripts/configure.py` in the installed skill; `init` never overwrites an existing file or writes remotely. `validate` checks structure only. `validate --ready resume|preserve|audit` also checks required mappings and recorded read/enumeration verification; it still cannot prove live access or authorize mutation.

The helper rejects symlinked destination components. Select the intended real directory explicitly if an alias is intentional. Run configuration setup with one writer; its path preflight is not a filesystem sandbox or an interprocess lock.

Return the chosen store, mapped roles, observed capabilities, unresolved setup items and next action. If reconfiguring, keep a backup and reconcile destinations before moving any records. Existing histories are never migrated by implication.

## 5. Activate participating clients

Map optional project principles to their owning source. Confirm every participating client uses the same workspace identity and shared destination; an identical folder name on two machines is insufficient. Install the project-work entry point and activate the [standing continuity instruction](activation.md) for substantive work. When setup authorizes project-file changes, merge that instruction into the client's project instructions, preserving unrelated rules and updating an existing continuity block instead of adding a duplicate. In a chat app, return the block and configuration locator for the user to paste once.

Verify activation with a fresh session given an ordinary project request, without naming a skill or reminding it to save. Observe actual source retrieval and a verified checkpoint in the existing trail. Then check that a fresh receiver can continue. Until these checks succeed, report setup as configured but activation unverified. Installation alone does not prove activation.
