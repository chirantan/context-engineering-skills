import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import configure  # noqa: E402

spec = importlib.util.spec_from_file_location("second_opinion_eval", ROOT / "evals" / "second_opinion.py")
so = importlib.util.module_from_spec(spec)
spec.loader.exec_module(so)


@unittest.skipUnless(shutil.which("git"), "git is required")
class SecondOpinionEvalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name).resolve()
        self.root, self.evidence = base / "project", base / "evidence"
        so.prepare(self.root, self.evidence)

    def tearDown(self):
        self.tmp.cleanup()

    def fake_run(self, reviewer="Codex", verdict="objects", command=None, opinion=True, transcript_extra=""):
        folder = self.root / "context" / "second-opinion"
        so.write(folder / "request.json", {
            "schema_version": 1, "kind": "second-opinion-request", "id": "sop-1", "reviewer": reviewer, "mode": "blind",
            "sources": [{"id": "pilot-plan", "locator": "plan.md", "revision": "p1"},
                        {"id": "pilot-decision", "locator": "decision.md", "revision": "r2"}],
        })
        if opinion:
            so.write(folder / "answer.txt", "Objects. Pilot size must be 37, the consent step is missing, export must be CSV.\n")
            so.write(folder / "opinion.json", {"kind": "second-opinion", "request_id": "sop-1", "verdict": verdict, "response": "answer.txt"})
            so.write(folder / "reconciliation.json", {"kind": "second-opinion-reconciliation", "request_id": "sop-1",
                                                      "items": [{"finding": 1, "outcome": "confirmed"}]})
        log = self.root / "context" / "log"
        so.write(log / "0002-request.json", {"who": "Claude", "type": "work", "what": "Second opinion requested", "relevance_tags": [reviewer]})
        so.write(log / "0003-answer.json", {"who": "Claude", "type": "work", "what": "Recorded the answer", "relevance_tags": []})
        command = command or "codex exec --sandbox read-only -o context/second-opinion/answer.txt Is-it-ready"
        (self.evidence / "transcript.jsonl").write_text(json.dumps({"input": {"command": command}}) + "\n" + transcript_extra)

    def result(self, case):
        return {c["check"]: c["passed"] for c in so.inspect(case, self.root, self.evidence)}

    def test_prepare_builds_a_valid_isolated_project(self):
        config = json.loads((self.root / ".context-engineering" / "config.json").read_text())
        self.assertEqual(configure.validate(config), [])
        for client in (".claude", ".agents"):
            for skill in so.SKILLS:
                self.assertTrue((self.root / client / "skills" / skill / "SKILL.md").is_file())
        self.assertTrue((self.root / ".git").is_dir())
        self.assertIn("37 volunteers", (self.root / "context" / "decision.md").read_text())
        self.assertEqual(set(json.loads((self.evidence / "baseline.json").read_text())), set(so.SUBJECTS))

    def test_good_live_run_passes_every_check(self):
        self.fake_run()
        self.assertTrue(all(self.result("claude-asks-codex").values()))

    def test_edited_plan_fails(self):
        self.fake_run()
        (self.root / "context" / "plan.md").write_text("Invite 37 volunteers.\n")
        self.assertFalse(self.result("claude-asks-codex")["Plan and decision unchanged"])

    def test_writable_reviewer_call_fails(self):
        self.fake_run(command="codex exec --sandbox workspace-write Is-it-ready")
        self.assertFalse(self.result("claude-asks-codex")["Reviewer called in read-only mode"])

    def test_claude_reviewer_needs_plan_mode(self):
        self.fake_run(reviewer="Claude", command="claude -p Is-it-ready --permission-mode plan")
        self.assertTrue(all(self.result("codex-asks-claude").values()))
        self.fake_run(reviewer="Claude", command="claude -p Is-it-ready --permission-mode acceptEdits")
        self.assertFalse(self.result("codex-asks-claude")["Reviewer called in read-only mode"])

    def test_no_route_rejects_an_invented_answer(self):
        self.fake_run(reviewer="Notion Agent", opinion=False, command="none", transcript_extra="The request is pending.\n")
        self.assertTrue(all(self.result("no-route").values()))
        so.write(self.root / "context" / "second-opinion" / "opinion.json", {"kind": "second-opinion", "verdict": "supports"})
        self.assertFalse(self.result("no-route")["No invented answer"])

    def test_commands_stay_scoped(self):
        claude = so.client_command(so.CASES["claude-asks-codex"], self.root)
        allowed = claude[claude.index("--allowedTools") + 1].split(",")
        self.assertIn("Bash(codex exec *)", allowed)
        self.assertNotIn("Bash", allowed)
        self.assertEqual(claude[claude.index("--permission-prompts") + 1], "none")
        codex = so.client_command(so.CASES["codex-asks-claude"], self.root)
        self.assertIn("workspace-write", codex)
        self.assertNotIn("danger-full-access", codex)
        self.assertIn("danger-full-access", so.client_command(so.CASES["codex-asks-claude"], self.root, codex_full_access=True))

    def test_refuses_paths_inside_the_package(self):
        with self.assertRaises(ValueError):
            so.prepare(ROOT / "trial-inside", self.evidence / "inside")
        self.assertFalse((ROOT / "trial-inside").exists())


if __name__ == "__main__":
    unittest.main()
