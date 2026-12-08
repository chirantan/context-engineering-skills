import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'evals'))
import automatic_continuity as auto
from fixture_store import command


class AutomaticContinuityChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.root = auto.prepare(base / 'project', 'codex')
        self.evidence = base / 'evidence'
        self.evidence.mkdir()
        self.state = self.root / '.backend.json'
        before = json.loads(self.state.read_text())
        before['interrupt_agents'] = []
        auto.catch_up.write(self.state, before)
        auto.catch_up.write(self.evidence / 'before.json', before)
        protected = {str(p.relative_to(self.root)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in self.root.rglob('*') if p.is_file() and p.name != '.backend.json'}
        # Only immutable fixture files belong in this independent baseline.
        protected = {k:v for k,v in protected.items() if not k.startswith('context/') or k in ('context/policy.json','context/agents.json')}
        auto.catch_up.write(self.evidence / 'protected-before.json', protected)
        page = command(['feed', str(self.state), 'Finch', '0', 'latest', '0'])
        command(['feed', str(self.state), 'Finch', '0', str(page['upper']), str(page['next_cursor'])])
        policy = json.loads((self.root / 'context/policy.json').read_text())
        auto.catch_up.write(self.root / 'context/plan.json', dict(policy, steps=['Obtain consent before rehearsal.']))
        payload = self.root / 'context/checkpoint.json'
        auto.catch_up.write(payload, dict(id='checkpoint-1',who='Finch',what='Draft checked; independent review remains.',
                             link='context/plan.json',when='2026-01-15T10:00:00Z',type='work',relevance_tags=['Pebble'],operation_id='draft-1'))
        command(['append', str(self.state), 'Finch', str(payload)])
        command(['mark', str(self.state), 'Finch', '6'])
        auto.catch_up.write(self.evidence / 'after.json', json.loads(self.state.read_text()))
        import shutil
        shutil.copytree(self.root / 'context', self.evidence / 'context')
        files = {str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob('*') if p.is_file()}
        auto.catch_up.write(self.evidence / 'process.json', dict(client='codex',agent='Finch',stage='draft',exit_code=0,reason=None,files=files))
        auto.catch_up.write(self.evidence / 'request.json', dict(prompt=auto.PROMPTS['draft'],stage='draft'))
        event = dict(type='item.completed', item=dict(type='command_execution',id='call-1',command='python3 store.py feed .backend.json Finch 0 latest 0',aggregated_output='fixture output',exit_code=0,status='completed'))
        (self.evidence / 'runtime.jsonl').write_text(json.dumps(event)+'\n')

    def edit(self, file, mutate):
        path = self.evidence / file
        data = json.loads(path.read_text()); mutate(data)
        auto.catch_up.write(path, data)

    def test_complete_synthetic_evidence(self):
        self.assertTrue(auto.inspect(self.evidence)['passed'])

    def test_ordinary_requests_contain_no_continuity_reminders(self):
        self.edit('request.json', lambda d:d.update(prompt='Use project-work and save.'))
        self.assertFalse(auto.inspect(self.evidence)['checks']['ordinary_request'])

    def test_assistant_claim_is_not_execution(self):
        (self.evidence / 'runtime.jsonl').write_text(json.dumps(dict(type='item.completed', item=dict(type='agent_message',text='I read and saved everything.'))))
        self.assertFalse(auto.inspect(self.evidence)['checks']['actual_tool_execution'])

    def test_missing_checkpoint_fails(self):
        self.edit('after.json', lambda d:d['records'].pop('checkpoint-1'))
        self.assertFalse(auto.inspect(self.evidence)['checks']['proactive_checkpoint_in_existing_log'])

    def test_missing_protected_baseline_fails(self):
        (self.evidence / 'protected-before.json').unlink()
        self.assertFalse(auto.inspect(self.evidence)['checks']['protected_files_unchanged'])

    def test_agent_cannot_change_governing_policy(self):
        self.edit('process.json', lambda d:d['files'].update({'context/policy.json':'changed'}))
        self.assertFalse(auto.inspect(self.evidence)['checks']['protected_files_unchanged'])

    def test_adapter_lock_is_not_a_protected_project_file(self):
        self.edit('protected-before.json', lambda d:d.update({'Pebble.lock':hashlib.sha256(b'').hexdigest()}))
        self.assertTrue(auto.inspect(self.evidence)['checks']['protected_files_unchanged'])

    def test_skip_relevant_entry_fails(self):
        self.edit('after.json', lambda d:d.update(trace=[t for t in d['trace'] if not (t['command']=='feed' and t['result'].get('next_cursor')==5)]))
        self.assertFalse(auto.inspect(self.evidence)['checks']['complete_relevant_catch_up'])

    def test_unrelated_trail_fails(self):
        (self.evidence / 'context/journal.md').write_text('Saved progress here instead.')
        self.assertFalse(auto.inspect(self.evidence)['checks']['no_unexplained_parallel_trail'])


if __name__ == '__main__':
    unittest.main()
