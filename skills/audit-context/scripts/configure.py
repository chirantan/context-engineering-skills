#!/usr/bin/env python3
"""Create and validate local context configuration. Never accesses a remote store."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

ROLES = {"artifacts", "registry", "journal", "decisions", "events", "state", "findings", "health", "projects", "tasks", "principles", "log", "agents", "routines"}
REQUIRED = {
    "resume": {"artifacts", "registry", "journal", "decisions"},
    "preserve": {"artifacts", "registry", "journal", "decisions", "events"},
    "audit": {"artifacts", "registry", "journal", "decisions", "events", "findings", "health"},
}
SECRET_KEYS = {"token", "apikey", "secret", "password", "authorization", "accesstoken", "refreshtoken", "clientsecret", "xapikey"}


def secret_key(key):
    return re.sub(r"[-_]", "", key.casefold()) in SECRET_KEYS


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def secret_errors(value, path="config"):
    errors = []
    if isinstance(value, dict):
        for key, child in value.items():
            if secret_key(key):
                errors.append(f"{path}.{key}: credentials must stay outside configuration")
            errors.extend(secret_errors(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            errors.extend(secret_errors(child, f"{path}[{i}]"))
    elif isinstance(value, str) and "://" in value:
        try:
            parsed = urlparse(value)
            if parsed.username or parsed.password or any(secret_key(key) for key, _ in parse_qsl(parsed.query, keep_blank_values=True)):
                errors.append(f"{path}: credential-bearing URL is not allowed")
        except ValueError:
            errors.append(f"{path}: malformed URL")
    return errors


def validate(config, ready=None):
    if not isinstance(config, dict):
        return ["config must be a JSON object"]
    errors = secret_errors(config)
    if type(config.get("schema_version")) is not int or config["schema_version"] != 1:
        errors.append("schema_version must be 1")
    if not nonempty(config.get("workspace_id")):
        errors.append("workspace_id must be nonempty")
    store = config.get("store")
    if not isinstance(store, dict):
        errors.append("store must be an object")
        store = {}
    kind = store.get("kind")
    if not isinstance(kind, str) or kind not in {"notion", "markdown", "custom"}:
        errors.append("store.kind must be notion, markdown or custom")
    if not nonempty(store.get("root")):
        errors.append("store.root must be nonempty")
    elif kind == "notion":
        try:
            parsed = urlparse(store["root"])
            host = parsed.hostname or ""
            if parsed.scheme != "https" or not any(host == d or host.endswith("." + d) for d in ("notion.so", "notion.com", "notion.site")):
                errors.append("Notion root must be an HTTPS Notion URL")
        except ValueError:
            errors.append("Notion root is malformed")
    if kind == "custom" and not nonempty(store.get("adapter")):
        errors.append("custom store requires store.adapter")
    if not isinstance(config.get("mode"), str) or config["mode"] not in {"read-only", "read-write"}:
        errors.append("mode must be read-only or read-write")
    roles = config.get("roles")
    if not isinstance(roles, dict):
        errors.append("roles must be an object")
        roles = {}
    for role, entry in roles.items():
        if role not in ROLES:
            errors.append(f"unknown role: {role}")
        if not isinstance(entry, dict) or not nonempty(entry.get("locator")):
            errors.append(f"roles.{role}.locator must be nonempty")
            continue
        for field in ("fields", "statuses"):
            mapping = entry.get(field, {})
            if not isinstance(mapping, dict) or not all(nonempty(k) and nonempty(v) for k, v in mapping.items()):
                errors.append(f"roles.{role}.{field} must map nonempty strings")
    log = roles.get("log")
    if isinstance(log, dict) and nonempty(log.get("locator")):
        for role in ("journal", "decisions", "events"):
            entry = roles.get(role)
            if isinstance(entry, dict) and entry.get("locator") != log["locator"]:
                errors.append(f"roles.{role} must use the unified log locator; select its records by Type")
        if ready and "catch_up" not in config:
            errors.append("a configured unified log requires catch_up before readiness")
    if "catch_up" in config:
        catch_up = config["catch_up"]
        if not isinstance(catch_up, dict):
            errors.append("catch_up must be an object")
        else:
            agents = catch_up.get("agents")
            if not isinstance(agents, dict) or not agents:
                errors.append("catch_up.agents must map declared agent names to read settings")
            else:
                markers = set()
                for agent, settings in agents.items():
                    if not nonempty(agent) or not isinstance(settings, dict):
                        errors.append("catch_up.agents requires nonempty names and object settings")
                        continue
                    marker = settings.get("marker")
                    if not nonempty(marker):
                        errors.append(f"catch_up.agents.{agent}.marker must be nonempty")
                    elif marker in markers:
                        errors.append("each agent requires a separate last-read marker")
                    else:
                        markers.add(marker)
                    if "view" in settings and not nonempty(settings["view"]):
                        errors.append(f"catch_up.agents.{agent}.view must be a nonempty saved-view locator")
        for role in ("log", "agents"):
            if role not in roles:
                errors.append(f"catch_up requires a mapping for {role}")
    verification = config.get("verification")
    if not isinstance(verification, dict):
        errors.append("verification must be an object")
        verification = {}
    for capability in ("read", "enumerate", "write"):
        value = verification.get(capability)
        if not isinstance(value, str) or value not in {"pass", "untested", "unsupported"}:
            errors.append(f"verification.{capability} must be pass, untested or unsupported")
    evidence = verification.get("evidence")
    if not isinstance(evidence, list) or not all(nonempty(x) for x in evidence):
        errors.append("verification.evidence must be a list of nonempty evidence descriptions")
    elif "pass" in verification.values() and not evidence:
        errors.append("passed verification requires evidence")
    policy = config.get("policy")
    if not isinstance(policy, dict):
        errors.append("policy must be an object")
        policy = {}
    if not isinstance(policy.get("repair"), str) or policy["repair"] not in {"propose", "safe-only"}:
        errors.append("policy.repair must be propose or safe-only")
    for field in ("candidate_limit", "context_char_budget"):
        if type(policy.get(field)) is not int or policy[field] <= 0:
            errors.append(f"policy.{field} must be a positive integer")
    if ready:
        for role in sorted(REQUIRED[ready] - roles.keys()):
            errors.append(f"{ready} requires a mapping for {role}")
        for capability in ("read", "enumerate"):
            if verification.get(capability) != "pass":
                errors.append(f"{ready} requires recorded {capability} verification")
    return errors


def scaffold(kind, root, workspace_id, adapter=None):
    if kind == "markdown":
        root = str(Path(root).expanduser().resolve())
    store = {"kind": kind, "root": root}
    if adapter:
        store["adapter"] = adapter
    result = {
        "schema_version": 1, "workspace_id": workspace_id,
        "store": store, "mode": "read-only", "roles": {},
        "verification": {"read": "untested", "enumerate": "untested", "write": "untested", "evidence": []},
        "policy": {"repair": "propose", "candidate_limit": 5, "context_char_budget": 12000},
    }
    errors = validate(result)
    if errors:
        raise ValueError("; ".join(errors))
    return result


def create_config(path, config):
    errors = validate(config)
    if errors:
        raise ValueError("; ".join(errors))
    path = Path(path).expanduser().absolute()
    for component in (path, *path.parents):
        if component.is_symlink():
            raise ValueError("refusing a symlink destination component; select the intended real directory explicitly")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation also closes the exists-check race.
    with path.open("x", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="create a local, unverified configuration without overwriting")
    init.add_argument("--store", choices=("notion", "markdown", "custom"), required=True)
    init.add_argument("--root", required=True)
    init.add_argument("--workspace-id", default="project")
    init.add_argument("--adapter")
    init.add_argument("--output", type=Path, default=Path(".context-engineering/config.json"))
    check = commands.add_parser("validate", help="check structure, not live permissions")
    check.add_argument("config", type=Path)
    check.add_argument("--ready", choices=tuple(REQUIRED))
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            config = scaffold(args.store, args.root, args.workspace_id, args.adapter)
            create_config(args.output, config)
            print(f"Created {args.output}. Local only; mappings and live verification are pending.")
            return 0
        config = json.loads(args.config.read_text(encoding="utf-8"))
        errors = validate(config, args.ready)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 2
        print("Configuration valid. Recorded readiness is not proof of current access or permission to write.")
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
