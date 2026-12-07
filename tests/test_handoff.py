import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

spec = importlib.util.spec_from_file_location('handoff', Path(__file__).resolve().parents[1] / 'scripts/handoff.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
cspec = importlib.util.spec_from_file_location('continuity', Path(__file__).resolve().parents[1] / 'evals/continuity.py')
c = importlib.util.module_from_spec(cspec)
cspec.loader.exec_module(c)

class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.p = dict(schema_version=1,kind='handoff',id='p1',project='harbor',sender='writer',created_at='2026-01-15T10:00:00Z',goal='Review plan',summary='Draft saved',next_action=dict(owner='reviewer',action='Check plan'),sources=[dict(id='plan',locator='plan.md',revision='r1',sha256=hashlib.sha256(b'plan').hexdigest())],decisions=[],principles=[],verification=[],unknowns=[],pending_operations=[])
        self.raw = json.dumps(self.p).encode()
        self.r = dict(schema_version=1,kind='receipt',id='r1',project='harbor',receiver='reviewer',received_at='2026-01-15T11:00:00Z',handoff_id='p1',handoff_sha256=hashlib.sha256(self.raw).hexdigest(),acceptance='accepted',source_checks=[dict(id='plan',observed_revision='r1',state='current',resolution='Read and independently checked')],verification=[dict(claim='Plan is reviewable',result='pass',evidence='review.txt')],next_action=dict(owner='writer',action='Resolve review findings'),blockers=[])

    def test_valid_pair(self):
        self.assertEqual(h.check_pair(self.p,self.r,self.raw),[])

    def test_receipt_cannot_acknowledge_changed_packet(self):
        self.assertTrue(h.check_pair(self.p,self.r,self.raw+b' '))

    def test_wrong_project_and_missing_source_rejected(self):
        self.r['project']='other'
        self.r['source_checks']=[]
        errors=h.check_pair(self.p,self.r,self.raw)
        self.assertTrue(any('different' in e for e in errors))
        self.assertTrue(any('not checked' in e for e in errors))

    def test_changed_revision_needs_refresh(self):
        self.r['source_checks'][0]['observed_revision']='r2'
        self.assertTrue(h.check_pair(self.p,self.r,self.raw))
        self.r['source_checks'][0]['state']='refreshed'
        self.assertEqual(h.check_pair(self.p,self.r,self.raw),[])

    def test_accepted_cannot_hide_unavailable_source(self):
        self.r['source_checks'][0]['state']='unavailable'
        self.assertTrue(h.check_pair(self.p,self.r,self.raw))

    def test_newly_discovered_unavailable_source_prevents_acceptance(self):
        self.r['source_checks'].append(dict(id='new-rule',observed_revision='unknown',state='unavailable',resolution='Access needed'))
        self.assertTrue(h.check_pair(self.p,self.r,self.raw))

    def test_partial_requires_explanation(self):
        self.r['acceptance']='partial'
        self.assertTrue(h.check_pair(self.p,self.r,self.raw))
        self.r['blockers']=['Missing source; continue independent review only']
        self.assertEqual(h.check_pair(self.p,self.r,self.raw),[])

    def test_pending_operation_cannot_claim_ready(self):
        self.p['pending_operations']=[dict(id='op1',recovery_action='Reconcile timeout')]
        self.raw=json.dumps(self.p).encode()
        self.r['handoff_sha256']=hashlib.sha256(self.raw).hexdigest()
        self.assertTrue(h.check_pair(self.p,self.r,self.raw))

    def test_current_source_bytes_and_changed_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            (root/'plan.md').write_bytes(b'plan')
            self.assertEqual(h.check_files(self.p,root),[])
            (root/'plan.md').write_bytes(b'changed')
            self.assertTrue(h.check_files(self.p,root))

    def test_path_escape_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            self.p['sources'][0]['locator']='../outside'
            self.assertTrue(h.check_files(self.p,root))
            self.p['sources'][0]['locator']='plan.md'
            (root/'plan.md').symlink_to(root/'other')
            self.assertTrue(h.check_files(self.p,root))

    def test_malformed_records_fail_cleanly(self):
        for value in (None,[],{},dict(self.p,created_at='2026-01-15'),dict(self.p,sources=[None]),dict(self.p,sources='bad')):
            self.assertTrue(h.validate(value,'handoff'))

    def test_malformed_receipt_arrays_return_errors(self):
        for key in ('source_checks','verification','blockers'):
            for value in (None,1,{},'bad'):
                self.assertTrue(h.validate(dict(self.r,**{key:value}),'receipt'))

    def test_decision_needs_owning_source(self):
        self.p['decisions']=[dict(id='d1',status='approved',scope='pilot',text='Use pilot',source_id='missing')]
        self.assertTrue(h.validate(self.p,'handoff'))

class RuntimeHarnessTests(unittest.TestCase):
    def test_existing_trial_is_preserved_before_client_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            evidence=root/'evidence';evidence.mkdir()
            trace=evidence/'sender.jsonl';trace.write_text('prior failure')
            with patch.object(c.subprocess,'run') as run:
                with self.assertRaises(FileExistsError):
                    c.run(root,'sender','codex',evidence)
                run.assert_not_called()
            self.assertEqual(trace.read_text(),'prior failure')

    def test_timeout_remains_explicit_with_saved_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();(root/'context').mkdir()
            (root/'context/state.json').write_text('{}')
            with patch.object(c.subprocess,'run',side_effect=subprocess.TimeoutExpired('client',600)):
                self.assertEqual(c.run(root,'sender','codex',root/'evidence'),124)
            result=json.loads((root/'evidence/sender-process.json').read_text())
            self.assertEqual(result['exit_code'],124)
            self.assertTrue((root/'evidence/sender-store/state.json').exists())

if __name__=='__main__':
    unittest.main()
