#!/usr/bin/env python3
"""Read-only validation of portable handoff packets and receiver receipts."""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(value, kind):
    errors = []
    if not isinstance(value, dict):
        return ['record must be an object']
    if type(value.get('schema_version')) is not int or value['schema_version'] != 1:
        errors.append('schema_version must be 1')
    if value.get('kind') != kind:
        errors.append('wrong record kind')
    fields = ['id', 'project'] + (['sender', 'created_at', 'goal', 'summary'] if kind == 'handoff' else ['receiver', 'received_at', 'handoff_id', 'handoff_sha256', 'acceptance'])
    for key in fields:
        if not text(value.get(key)):
            errors.append(key + ' must be nonempty text')
    time_key = 'created_at' if kind == 'handoff' else 'received_at'
    try:
        stamp = datetime.fromisoformat(value.get(time_key, '').replace('Z', '+00:00'))
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError()
    except (ValueError, TypeError, AttributeError):
        errors.append(time_key + ' must include date, time and timezone')
    action = value.get('next_action')
    if not isinstance(action, dict) or not all(text(action.get(k)) for k in ('owner', 'action')):
        errors.append('next_action needs owner and action')
    arrays = ['sources', 'decisions', 'principles', 'verification', 'unknowns', 'pending_operations'] if kind == 'handoff' else ['source_checks', 'verification', 'blockers']
    for key in arrays:
        if not isinstance(value.get(key), list):
            errors.append(key + ' must be an array')
    def rows(key, required, unique=False):
        items = value.get(key, [])
        if not isinstance(items, list):
            return []
        seen = set()
        for item in items:
            if not isinstance(item, dict) or not all(text(item.get(k)) for k in required):
                errors.append(key + ': invalid entry, required ' + ', '.join(required))
                continue
            if unique:
                if item['id'] in seen:
                    errors.append(key + ': duplicate id ' + item['id'])
                seen.add(item['id'])
        return [i for i in items if isinstance(i, dict)]
    checks = rows('verification', ('claim', 'result', 'evidence'))
    for check in checks:
        if check.get('result') not in ('pass', 'fail', 'unrun'):
            errors.append('invalid verification result')
    if kind == 'handoff':
        sources = rows('sources', ('id', 'locator', 'revision'), True)
        if not sources:
            errors.append('sources must include the actual artifact and governing sources')
        ids = [s.get('id') for s in sources]
        for source in sources:
            if 'sha256' in source and (not isinstance(source['sha256'], str) or not re.fullmatch('[a-f0-9]{64}', source['sha256'])):
                errors.append('invalid source sha256')
        for decision in rows('decisions', ('id', 'status', 'scope', 'text', 'source_id'), True):
            if decision.get('source_id') not in ids:
                errors.append('decision source is missing from sources')
            if decision.get('status') not in ('proposed', 'approved', 'partially-superseded', 'superseded', 'rejected'):
                errors.append('invalid decision status')
        rows('principles', ('id', 'version', 'application'), True)
        rows('pending_operations', ('id', 'recovery_action'), True)
    else:
        if value.get('acceptance') not in ('accepted', 'partial', 'blocked'):
            errors.append('invalid acceptance')
        digest = value.get('handoff_sha256')
        if not isinstance(digest, str) or not re.fullmatch('[a-f0-9]{64}', digest):
            errors.append('invalid handoff_sha256')
        source_checks = rows('source_checks', ('id', 'observed_revision', 'state', 'resolution'), True)
        for check in source_checks:
            if check.get('state') not in ('current', 'refreshed', 'unavailable'):
                errors.append('invalid source check state')
        if value.get('acceptance') == 'accepted':
            if value.get('blockers'):
                errors.append('accepted receipt cannot have blockers')
            if any(c.get('state') == 'unavailable' for c in source_checks):
                errors.append('accepted receipt cannot contain any unavailable source')
            if any(c.get('result') != 'pass' for c in checks) or not checks:
                errors.append('accepted receipt needs passing verification')
        elif not value.get('blockers'):
            errors.append('partial or blocked receipt needs explicit limitations')
    return errors


def check_pair(packet, receipt, packet_bytes):
    errors = validate(packet, 'handoff') + validate(receipt, 'receipt')
    if errors:
        return errors
    if receipt['handoff_id'] != packet['id'] or receipt['project'] != packet['project']:
        errors.append('receipt refers to a different packet or project')
    if receipt['handoff_sha256'] != hashlib.sha256(packet_bytes).hexdigest():
        errors.append('receipt digest does not match exact packet bytes')
    checked = {r['id']: r for r in receipt['source_checks']}
    for source in packet['sources']:
        result = checked.get(source['id'])
        if result is None:
            errors.append('source not checked: ' + source['id'])
        elif result['state'] == 'current' and result['observed_revision'] != source['revision']:
            errors.append('changed revision marked current: ' + source['id'])
        elif result['state'] == 'unavailable' and receipt['acceptance'] == 'accepted':
            errors.append('accepted receipt has unavailable source: ' + source['id'])
    if packet['pending_operations'] and receipt['acceptance'] == 'accepted':
        errors.append('pending operations require a partial receipt and explicit recovery')
    return errors


def check_files(packet, root):
    errors = []
    root = Path(root).absolute()
    if any(p.is_symlink() for p in (root, *root.parents)):
        return ['root has symlink component; select the real root']
    root = root.resolve()
    for source in packet['sources']:
        if 'sha256' not in source:
            continue
        locator = Path(source['locator'])
        if locator.is_absolute() or '..' in locator.parts:
            errors.append('file locator must stay relative to root: ' + source['id'])
            continue
        path = root / locator
        if any(p.is_symlink() for p in (path, *path.parents)):
            errors.append('symlink file locator: ' + source['id'])
            continue
        try:
            if hashlib.sha256(path.read_bytes()).hexdigest() != source['sha256']:
                errors.append('source bytes changed: ' + source['id'])
        except OSError:
            errors.append('source unavailable: ' + source['id'])
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check'])
    parser.add_argument('packet', type=Path)
    parser.add_argument('--receipt', type=Path)
    parser.add_argument('--root', type=Path)
    args = parser.parse_args()
    try:
        raw = args.packet.read_bytes()
        packet = json.loads(raw)
        errors = validate(packet, 'handoff')
        if args.receipt:
            errors += check_pair(packet, json.loads(args.receipt.read_bytes()), raw)
        if args.root and not errors:
            errors += check_files(packet, args.root)
        if errors:
            print('\n'.join(dict.fromkeys(errors)), file=sys.stderr)
            return 2
        print('Structure and requested consistency checks passed. Truth, authority and actual execution still require evidence.')
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
