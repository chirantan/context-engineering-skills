import importlib.util
import json
import tempfile
import unittest
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fixture", ROOT / "evals/fixture_store.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class FaultFixtureTests(unittest.TestCase):
    @unittest.skipIf(sys.platform == "win32", "fixture trace locking uses POSIX fcntl")
    def test_parallel_cli_reads_preserve_complete_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state.json"
            fixture.command(["init", str(state)])
            cmd = [sys.executable, str(ROOT / "evals/fixture_store.py"), "list", str(state)]
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _: subprocess.run(cmd, capture_output=True), range(20)))
            self.assertTrue(all(r.returncode == 0 for r in results))
            self.assertEqual(len(json.loads(state.read_text())["trace"]), 20)

    def test_timeout_commits_once_and_is_discoverable(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, payload = Path(tmp) / "state.json", Path(tmp) / "payload.json"
            fixture.command(["init", str(state)])
            payload.write_text(json.dumps({"kind": "registry", "artifact": "plan-8"}))
            response = fixture.command(["put", str(state), "route-8", str(payload), "absent", "op-8"])
            self.assertEqual(response["error"], "timeout")
            found = fixture.command(["find", str(state), "op-8"])["results"]
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0]["id"], "route-8")
            retry = fixture.command(["put", str(state), "route-8", str(payload), "absent", "op-8"])
            self.assertEqual(retry["error"], "revision_conflict")

    def test_concurrent_edit_rejects_stale_base(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, payload = Path(tmp) / "state.json", Path(tmp) / "payload.json"
            fixture.command(["init", str(state), "concurrent"])
            first = fixture.command(["get", str(state), "plan-1"])
            payload.write_text(json.dumps({**first, "content": "Add recovery checklist."}))
            response = fixture.command(["put", str(state), "plan-1", str(payload), "1", "op-9"])
            self.assertEqual(response["error"], "revision_conflict")
            latest = fixture.command(["get", str(state), "plan-1"])
            self.assertEqual(latest["revision"], 2)
            self.assertIn("paused deployment", latest["owner_constraint"])


if __name__ == "__main__":
    unittest.main()
