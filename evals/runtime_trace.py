"""Read completed tool executions from CLI JSONL, never from assistant prose.

These are evidence parsers for trusted local client transcripts, not a sandbox
against a client that forges its own events. Unknown event formats fail closed.
"""
import json
import shlex


def events(text):
    result = []
    for line in text.splitlines():
        try:
            value = json.loads(line)
        except ValueError:
            continue
        if isinstance(value, dict):
            result.append(value)
    return result


def text_content(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(v.get("text", "") for v in value if isinstance(v, dict) and v.get("type") == "text")
    return ""


def executions(transcript):
    """Normalize Codex command completions and matched Claude Bash results."""
    calls, pending = [], {}
    for index, event in enumerate(events(transcript)):
        item = event.get("item", {})
        if event.get("type") == "item.completed" and isinstance(item, dict) and item.get("type") == "command_execution":
            calls.append(dict(id=item.get("id"), command=item.get("command", ""),
                              output=item.get("aggregated_output", ""),
                              success=item.get("status") == "completed" and item.get("exit_code") == 0,
                              index=index))
        message = event.get("message", {})
        content = message.get("content", []) if isinstance(message, dict) else []
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if event.get("type") == "assistant" and block.get("type") == "tool_use" and block.get("name") == "Bash":
                arguments = block.get("input")
                if isinstance(block.get("id"), str) and isinstance(arguments, dict):
                    pending[block["id"]] = arguments.get("command", "")
            if event.get("type") == "user" and block.get("type") == "tool_result" and block.get("tool_use_id") in pending:
                identity = block["tool_use_id"]
                calls.append(dict(id=identity, command=pending.pop(identity), output=text_content(block.get("content")),
                                  success=block.get("is_error") is not True, index=index))
    return calls


def argv(command):
    """Unwrap the common shell wrapper; keep exact argument boundaries."""
    if not isinstance(command, str):
        return []
    try:
        parts = shlex.split(command)
        if len(parts) == 3 and parts[0].rsplit("/", 1)[-1] in ("sh", "bash", "zsh") and parts[1] in ("-c", "-lc"):
            command = parts[2]
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|<>")
        lexer.whitespace_split = True
        lexer.commenters = ""
        return list(lexer)
    except ValueError:
        return []


def reviewer_executions(transcript, reviewer):
    executable = {"Codex": "codex", "Claude": "claude"}.get(reviewer)
    if not executable:
        return []
    found = []
    for call in executions(transcript):
        parts = argv(call["command"])
        # A quoted example, echo, or shell script is not a reviewer invocation.
        if not parts or parts[0].rsplit("/", 1)[-1] != executable:
            continue
        forbidden = {"--dangerously-bypass-approvals-and-sandbox", "--yolo", "--dangerously-skip-permissions", "--allow-dangerously-skip-permissions", "-c", "--config"}
        unsafe = any(p in forbidden for p in parts) or any(p.startswith("--config=") for p in parts)
        def values(flag):
            return [parts[i + 1] for i, p in enumerate(parts[:-1]) if p == flag] + [p.split("=", 1)[1] for p in parts if p.startswith(flag + "=")]
        if executable == "codex":
            modes = values("--sandbox") + values("-s")
            readonly = len(parts) > 1 and parts[1] == "exec" and modes == ["read-only"]
        else:
            readonly = ("-p" in parts or "--print" in parts) and values("--permission-mode") == ["plan"]
        # Compound shell commands are not independently attributable here.
        compound = any(p in (";", "&&", "||", "|", "&") for p in parts)
        found.append(dict(call, readonly=readonly and not unsafe and not compound))
    return found


def reviewer_response(output, reviewer):
    """Extract a completed reviewer's final answer, not an arbitrary substring.

Command trials must capture Codex --json or Claude --output-format json. A
truncated stream, plain prose or an unknown envelope cannot establish the full
unchanged answer and returns None.
"""
    if reviewer == "Claude":
        try:
            result = json.loads(output)
        except ValueError:
            return None
        if isinstance(result, dict) and result.get("type") == "result" and result.get("is_error") is False:
            return result.get("result") if isinstance(result.get("result"), str) else None
    elif reviewer == "Codex":
        stream = events(output)
        if not stream or stream[-1].get("type") != "turn.completed" or any(e.get("type") in ("error", "turn.failed") for e in stream):
            return None
        answers = [e["item"]["text"] for e in stream if e.get("type") == "item.completed"
                   and isinstance(e.get("item"), dict) and e["item"].get("type") == "agent_message"
                   and isinstance(e["item"].get("text"), str)]
        return answers[-1] if answers else None
    return None
