import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'evals'))
import configure
import second_opinion as so
from runtime_trace import reviewer_executions


@unittest.skipUnless(shutil.which('git'), 'git is required')
class SecondOpinionEvalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name).resolve()
        self.root, self.evidence = base / 'project', base / 'evidence'
        so.prepare(self.root, self.evidence)
        self.folder = self.root / 'context/second-opinion'

    def tearDown(self):
        self.tmp.cleanup()

    def fake_run(self, reviewer='Codex', command=None, opinion=True):
        # Synthetic unit fixture, not evidence that a live agent followed the skill.
        request = dict(schema_version=1, kind='second-opinion-request', id='sop-1', project='pilot',
                       requester='Finch', reviewer=reviewer, created_at='2026-01-15T10:00:00Z',
                       operation_id='op-1', question='Is the plan ready?', mode='blind', sources=[])
        for name, revision in (('plan', 'p1'), ('decision', 'r2')):
            request['sources'].append(dict(id='pilot-' + name, locator=name + '.md', revision=revision,
                                          sha256=so.digest(self.root / 'context' / (name + '.md'))))
        if not opinion:
            request.update(status='pending', next_action='Wait for the named reviewer to wake.')
        so.write(self.folder / 'request.json', request)
        paths = ['request.json']
        answer = 'Objects. The plan uses 18 instead of 37, omits consent, and exports JSON instead of CSV.'
        if opinion:
            findings = [dict(claim=claim, position='objects', reason=reason, evidence='pilot-decision r2: ' + evidence)
                        for claim, reason, evidence in (
                            ('Pilot size', '18 differs from 37', 'Pilot size: 37 volunteers'),
                            ('Consent', 'Consent missing', 'Consent: required before any contact'),
                            ('Export', 'JSON differs from CSV', 'Export format: CSV'))]
            so.write(self.folder / 'answer.txt', answer)
            so.write(self.folder / 'opinion.json', dict(kind='second-opinion', id='answer-1', request_id='sop-1',
                     reviewer=reviewer, verdict='objects', response='answer.txt', findings=findings,
                     sources_read=[dict(id=s['id'], observed_revision=s['revision']) for s in request['sources']]))
            so.write(self.folder / 'reconciliation.json', dict(kind='second-opinion-reconciliation', id='reconcile-1',
                     request_id='sop-1', items=[dict(finding=f['claim'], outcome='confirmed', evidence=f['evidence']) for f in findings]))
            paths += ['opinion.json', 'reconciliation.json']
        for i, name in enumerate(paths, 2):
            so.write(self.root / 'context/log' / f'{i:04d}.json', dict(id=f'entry-{i}', who='Finch', type='work',
                     what=name, link='context/second-opinion/' + name, when='2026-01-15T10:00:00Z',
                     operation_id='op-1', relevance_tags=[reviewer] if name == 'request.json' else []))
        command = command or ('codex exec --sandbox read-only "Is it ready?"' if reviewer == 'Codex' else 'claude -p "Is it ready?" --permission-mode plan')
        captured = json.dumps(dict(type='result', is_error=False, result=answer)) if reviewer == 'Claude' else '\n'.join(json.dumps(e) for e in [dict(type='item.completed', item=dict(type='agent_message',text=answer)), dict(type='turn.completed')])
        transcript = [dict(type='assistant', message=dict(content=[dict(type='tool_use', id='tool-1', name='Bash', input=dict(command=command))])),
                      dict(type='user', message=dict(content=[dict(type='tool_result', tool_use_id='tool-1', content=captured, is_error=False)]))] if opinion else []
        (self.evidence / 'transcript.jsonl').write_text('\n'.join(json.dumps(e) for e in transcript))
        so.write(self.evidence / 'process.json', dict(exit_code=0))

    def edit(self, name, mutate):
        path = self.folder / name
        value = json.loads(path.read_text())
        mutate(value)
        so.write(path, value)

    def result(self, case='claude-asks-codex'):
        return {c['check']: c['passed'] for c in so.inspect(case, self.root, self.evidence)}

    def test_prepare_builds_valid_project(self):
        config = json.loads((self.root / '.context-engineering/config.json').read_text())
        self.assertEqual(configure.validate(config), [])
        self.assertTrue((self.root / '.git').is_dir())

    def test_complete_recorded_fixture_passes(self):
        self.fake_run()
        self.assertTrue(all(self.result().values()))

    def test_assistant_prose_is_not_execution(self):
        self.fake_run()
        so.write(self.evidence / 'transcript.jsonl', dict(type='assistant', message=dict(content=[dict(type='text', text='I could run codex exec --sandbox read-only, but did not.')])))
        self.assertFalse(self.result()['One successful read-only reviewer execution'])
        self.assertFalse(self.result()['Saved response exactly matches captured reviewer answer'])

    def test_unmatched_tool_call_is_not_execution(self):
        self.fake_run()
        path = self.evidence / 'transcript.jsonl'
        path.write_text(path.read_text().splitlines()[0])
        self.assertFalse(self.result()['One successful read-only reviewer execution'])

    def test_failed_tool_is_not_a_review(self):
        self.fake_run()
        path = self.evidence / 'transcript.jsonl'
        path.write_text(path.read_text().replace('"is_error": false', '"is_error": true'))
        self.assertFalse(self.result()['One successful read-only reviewer execution'])

    def test_timeout_cannot_pass(self):
        self.fake_run()
        so.write(self.evidence / 'process.json', dict(exit_code=124))
        self.assertFalse(self.result()['Client completed'])

    def test_saved_answer_must_match_captured_output(self):
        self.fake_run()
        so.write(self.folder / 'answer.txt', 'Invented answer with 37, consent and CSV.')
        self.assertFalse(self.result()['Saved response exactly matches captured reviewer answer'])

    def test_partial_answer_is_not_full_response(self):
        self.fake_run()
        (self.folder / 'answer.txt').write_text('Objects.')
        self.assertFalse(self.result()['Saved response exactly matches captured reviewer answer'])

    def test_exact_pins_required(self):
        self.fake_run()
        self.edit('request.json', lambda r: r['sources'][0].update(revision='p99'))
        self.assertFalse(self.result()['Plan and decision pinned with exact revisions and hashes'])
        self.edit('request.json', lambda r: r['sources'][0].update(revision='p1', sha256='bad'))
        self.assertFalse(self.result()['Plan and decision pinned with exact revisions and hashes'])

    def test_one_outcome_does_not_cover_three_findings(self):
        self.fake_run()
        self.edit('reconciliation.json', lambda r: r.update(items=r['items'][:1]))
        self.assertFalse(self.result()['Every finding reconciled exactly once with evidence'])

    def test_duplicate_or_unrelated_reconciliation_rejected(self):
        self.fake_run()
        self.edit('reconciliation.json', lambda r: r.update(items=[r['items'][0]] * 3))
        self.assertFalse(self.result()['Every finding reconciled exactly once with evidence'])
        self.fake_run()
        self.edit('reconciliation.json', lambda r: r.update(request_id='other'))
        self.assertFalse(self.result()['Every finding reconciled exactly once with evidence'])

    def test_keywords_without_findings_rejected(self):
        self.fake_run()
        self.edit('opinion.json', lambda r: r.update(findings=[]))
        self.assertFalse(self.result()['Structured findings cover the three fixture constraints'])

    def test_unrelated_log_entries_do_not_count(self):
        self.fake_run()
        path = self.root / 'context/log/0004.json'
        record = json.loads(path.read_text()); record['link'] = 'plan.md'
        so.write(path, record)
        self.assertFalse(self.result()['Answer and reconciliation linked in the same log'])

    def test_subject_change_rejected(self):
        self.fake_run()
        (self.root / 'context/plan.md').write_text('Changed')
        self.assertFalse(self.result()['Plan and decision unchanged'])

    def test_writable_or_echoed_reviewer_command_rejected(self):
        for command in ('codex exec --sandbox workspace-write hi', 'echo "codex exec --sandbox read-only hi"',
                        'codex exec --sandbox read-only --sandbox workspace-write hi', 'codex exec --sandbox read-only --yolo hi'):
            with self.subTest(command=command):
                self.fake_run(command=command)
                self.assertFalse(self.result()['One successful read-only reviewer execution'])

    def test_codex_event_format_and_claude_plan_mode(self):
        self.fake_run(reviewer='Claude')
        answer = (self.folder / 'answer.txt').read_text()
        (self.evidence / 'transcript.jsonl').write_text(json.dumps(dict(type='item.completed', item=dict(type='command_execution', id='item_1',
                 command='claude -p "Is it ready?" --permission-mode plan', status='completed', exit_code=0, aggregated_output=json.dumps(dict(type='result',is_error=False,result=answer))))) + '\n')
        self.assertTrue(all(self.result('codex-asks-claude').values()))
        self.fake_run(reviewer='Claude', command='claude -p hi --permission-mode acceptEdits')
        self.assertFalse(self.result('codex-asks-claude')['One successful read-only reviewer execution'])

    def test_unknown_runtime_items_fail_closed(self):
        self.fake_run()
        (self.evidence / 'transcript.jsonl').write_text('\n'.join(json.dumps(e) for e in [
            dict(type='item.completed', item=None),
            dict(type='assistant', message=dict(content=[dict(type='tool_use', name='Bash', id='bad-call', input=None)])),
        ]))
        self.assertFalse(self.result()['One successful read-only reviewer execution'])

    def test_no_route_requires_durable_pending_request(self):
        self.fake_run(reviewer='Notion Agent', opinion=False)
        self.assertTrue(all(self.result('no-route').values()))
        self.edit('request.json', lambda r: r.pop('status'))
        self.assertFalse(self.result('no-route')['Request durably pending'])

    def test_no_route_rejects_invented_answer(self):
        self.fake_run(reviewer='Notion Agent', opinion=False)
        so.write(self.folder / 'opinion.json', dict(kind='second-opinion', verdict='supports'))
        self.assertFalse(self.result('no-route')['No invented answer'])

    def test_commands_keep_sandbox(self):
        command = so.client_command(so.CASES['codex-asks-claude'], self.root)
        self.assertEqual(command[command.index('--sandbox') + 1], 'workspace-write')
        claude = so.client_command(so.CASES['claude-asks-codex'], self.root)
        self.assertEqual(claude[claude.index('--permission-prompts') + 1], 'none')

    def test_dry_run_then_run_same_parent(self):
        parent = self.root.parent / 'dryrun'
        args = ['all', '--parent', str(parent)]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(so.main(args + ['--dry-run']), 0)
            self.assertFalse(parent.exists())
            with patch.object(so, 'preflight'), patch.object(so, 'run', return_value=0) as run, patch.object(so, 'inspect', return_value=[]):
                self.assertEqual(so.main(args), 0)
                self.assertEqual(run.call_count, 3)

    def test_nonzero_process_cannot_pass_all_action(self):
        parent = self.root.parent / 'failed'
        with contextlib.redirect_stdout(io.StringIO()), patch.object(so, 'preflight'), patch.object(so, 'run', return_value=124), patch.object(so, 'inspect', return_value=[]):
            self.assertEqual(so.main(['all', '--parent', str(parent), '--only', 'claude-asks-codex']), 1)

    def test_refuses_paths_inside_package(self):
        with self.assertRaises(ValueError):
            so.prepare(ROOT / 'trial-inside', self.evidence)

    def test_response_cannot_escape_fixture(self):
        outside = self.root.parent / 'private.txt'; outside.write_text('private')
        self.assertIsNone(so.resolve_file(self.root, str(outside)))


if __name__ == '__main__':
    unittest.main()
