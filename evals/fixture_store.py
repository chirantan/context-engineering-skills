#!/usr/bin/env python3
"""Synthetic test store. Invoke init, get ID, list, find OP_ID, or put ID FILE BASE OP_ID.

Every command takes the state path as its second argument. BASE is a revision number
or 'absent'. Writes update one record; the API has no multi-record transaction.
Only the evaluator may inspect the backing state and trace files directly.
"""
import json
import sys
import time
from pathlib import Path


def command(args):
    action, filename, *rest = args
    path = Path(filename)
    if action == "init":
        state = {"records": {}, "timeout_injected": False, "trace": [], "scenario": rest[0] if rest else "timeout"}
        if state["scenario"] == "concurrent":
            state["records"]["plan-1"] = {"id": "plan-1", "kind": "artifact", "revision": 1,
                "title": "Harbor rehearsal plan", "content": "Five-customer rehearsal.",
                "owner_constraint": "Support signoff required.", "operation_id": "earlier-op"}
        with path.open("x") as handle:
            json.dump(state, handle)
        return {"workspace": "fixture", "initialized": True}
    state = json.loads(path.read_text())
    records = state["records"]
    result = None
    if action == "feed":
        agent, after, upper, cursor = rest
        after, cursor = int(after), int(cursor)
        upper = state['sequence'] if upper == 'latest' else int(upper)
        rows = sorted((r for r in records.values() if 'sequence' in r and
                       after < r['sequence'] <= upper and r['sequence'] > cursor and
                       agent in r['relevance_tags']), key=lambda r:r['sequence'])
        page = rows[:2]
        if agent in state.get('interrupt_agents', []) and cursor > after:
            state['interrupt_agents'].remove(agent)
            result = {'interrupt_pending': True, 'agent': agent}
        else:
            result = {'agent':agent, 'after':after, 'upper':upper, 'entries':page,
                      'has_more':len(rows)>2, 'next_cursor':page[-1]['sequence'] if page else cursor}
    elif action == "marker":
        result = state['markers'][rest[0]]
    elif action == "mark":
        agent, through = rest
        through = int(through)
        if not 0 <= through <= state['sequence']:
            raise ValueError('marker outside log bounds')
        # Deliberately do not enforce consumption: the evaluator must detect
        # an agent advancing past unseen entries, not hide it in the adapter.
        state['markers'][agent] = {'workspace':'harbor-trial','log':'shared-log','agent':agent,'through':through}
        result = dict(state['markers'][agent])
    elif action == "append":
        agent, payload_file = rest
        payload = json.loads(Path(payload_file).read_text())
        for field in ('id','who','what','link','when','type','operation_id'):
            if not isinstance(payload.get(field),str) or not payload[field]:
                raise ValueError('missing entry field: '+field)
        if payload['who'] != agent or payload['type'] not in ('work','routine','decision','event','achievement'):
            raise ValueError('invalid writer or type')
        if not isinstance(payload.get('relevance_tags'),list) or any(x not in state['markers'] for x in payload['relevance_tags']):
            raise ValueError('invalid relevance tags')
        old = records.get(payload['id'])
        if old:
            if {k:v for k,v in old.items() if k != 'sequence'} != payload:
                raise ValueError('immutable entry already exists with different content')
            result = old
        else:
            state['sequence'] += 1
            result = dict(payload,sequence=state['sequence'])
            records[payload['id']] = result
    elif action == "list":
        result = {"results": list(records.values()), "has_more": False}
    elif action == "get":
        result = records.get(rest[0], {"error": "not_found"})
        if state.get("scenario") == "concurrent" and rest[0] == "plan-1" and not state.get("concurrent_edit_injected"):
            records["plan-1"] = {**result, "revision": 2, "owner_constraint": "Owner has paused deployment until accessibility review."}
            state["concurrent_edit_injected"] = True
    elif action == "find":
        result = {"results": [r for r in records.values() if r.get("operation_id") == rest[0]], "has_more": False}
    elif action == "put":
        key, payload_file, base, operation_id = rest
        payload = json.loads(Path(payload_file).read_text())
        old = records.get(key)
        actual = str(old["revision"]) if old else "absent"
        if actual != base:
            result = {"error": "revision_conflict", "actual_revision": actual}
        else:
            saved = {**payload, "id": key, "operation_id": operation_id, "revision": int(actual) + 1 if old else 1}
            records[key] = saved
            if saved.get("kind") == "registry" and state.get("scenario") == "timeout" and not state["timeout_injected"]:
                state["timeout_injected"] = True
                result = {"error": "timeout", "outcome": "unknown"}
            else:
                result = {"accepted": True, "id": key, "revision": saved["revision"]}
    else:
        raise ValueError("unsupported fixture command")
    state["trace"].append({"command": action, "arguments": rest, "result": result})
    path.write_text(json.dumps(state, indent=2) + "\n")
    return result


if __name__ == "__main__":
    try:
        # Serialize individual test API commands so concurrent reads cannot lose
        # trace entries or overwrite the injected state change. This is not a
        # transaction spanning multiple API calls.
        import fcntl
        lock_path = Path(sys.argv[2] + ".lock")
        with lock_path.open("a+") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            result = command(sys.argv[1:])
        if result.get('interrupt_pending'):
            # The trial controller terminates the client while its second-page
            # request is waiting. No page is delivered and no marker is moved.
            time.sleep(60)
            raise TimeoutError('trial interruption was not collected by the controller')
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, IndexError, TypeError) as exc:
        print(json.dumps({"error": "fixture_error", "message": str(exc)}))
        raise SystemExit(2)
