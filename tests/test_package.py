import copy
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


configure, builder = module("configure"), module("build")


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.config = configure.scaffold("markdown", "context", "sample")

    def test_scaffold_is_local_read_only_unverified(self):
        self.assertEqual(self.config["mode"], "read-only")
        self.assertEqual(self.config["roles"], {})
        self.assertEqual(self.config["verification"]["write"], "untested")
        self.assertTrue(Path(self.config["store"]["root"]).is_absolute())
        self.assertEqual(configure.validate(self.config), [])

    def test_readiness_does_not_follow_from_scaffold(self):
        errors = configure.validate(self.config, "resume")
        self.assertTrue(any("registry" in e for e in errors))
        self.assertTrue(any("verification" in e for e in errors))

    def test_read_only_ready_is_not_write_authority(self):
        self.config["roles"] = {x: {"locator": x + ".json"} for x in configure.REQUIRED["resume"]}
        self.config["verification"].update(read="pass", enumerate="pass", evidence=["Known fixture read; full local enumeration at recorded observation time."])
        self.assertEqual(configure.validate(self.config, "resume"), [])
        self.assertEqual(self.config["mode"], "read-only")
        self.assertEqual(self.config["verification"]["write"], "untested")

    def test_existing_config_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp).resolve() / "config.json"
            configure.create_config(p, self.config)
            before = p.read_bytes()
            with self.assertRaises(FileExistsError):
                configure.create_config(p, self.config)
            self.assertEqual(p.read_bytes(), before)

    def unified_config(self):
        config = copy.deepcopy(self.config)
        config["roles"] = {x: {"locator": x + ".json"} for x in configure.REQUIRED["resume"]}
        for role in ("log", "journal", "decisions", "events"):
            config["roles"][role] = {"locator": "log", "fields": {"type": "Type"}}
        config["roles"]["agents"] = {"locator": "agents.json"}
        config["roles"]["routines"] = {"locator": "routines.json"}
        config["catch_up"] = {"agents": {
            "Finch": {"marker": "markers/finch.json", "view": "views/finch"},
            "Pebble": {"marker": "markers/pebble.json"},
        }}
        config["verification"].update(read="pass", enumerate="pass", evidence=["Synthetic scoped log and boundary inspected."])
        return config

    def test_unified_roles_share_one_log_without_write_authority(self):
        config = self.unified_config()
        self.assertEqual(configure.validate(config, "resume"), [])
        self.assertEqual(configure.validate(config, "preserve"), [])
        self.assertEqual(config["mode"], "read-only")
        self.assertEqual(config["verification"]["write"], "untested")

    def test_unified_log_rejects_parallel_journal_decision_or_event_store(self):
        for role in ("journal", "decisions", "events"):
            with self.subTest(role=role):
                config = self.unified_config()
                config["roles"][role]["locator"] = "separate-trail"
                self.assertTrue(any(f"roles.{role}" in e for e in configure.validate(config)))

    def test_catch_up_needs_identity_marker_and_registry(self):
        config = self.unified_config()
        del config["catch_up"]["agents"]
        self.assertTrue(any("catch_up.agents" in e for e in configure.validate(config)))
        config = self.unified_config()
        del config["catch_up"]["agents"]["Finch"]["marker"]
        self.assertTrue(any("Finch.marker" in e for e in configure.validate(config)))
        config = self.unified_config()
        config["catch_up"]["agents"]["Pebble"]["marker"] = "markers/finch.json"
        self.assertTrue(any("separate last-read marker" in e for e in configure.validate(config)))
        for missing in ("log", "agents"):
            config = self.unified_config()
            del config["roles"][missing]
            self.assertTrue(any("mapping for " + missing in e for e in configure.validate(config)))
        config = self.unified_config()
        del config["catch_up"]
        self.assertEqual(configure.validate(config), [])
        self.assertTrue(any("catch_up" in e for e in configure.validate(config, "resume")))

    def test_malformed_catch_up_fails_without_crashing(self):
        for value in (None, [], "view", {}, {"agents": []}, {"agents": {}}, {"agents": {"": {}}}, {"agents": {"Finch": None}}, {"agents": {"Finch": {"marker": [], "view": []}}}):
            with self.subTest(value=value):
                config = self.unified_config()
                config["catch_up"] = value
                self.assertTrue(configure.validate(config))

    def test_catch_up_view_optional_and_credentials_still_rejected(self):
        config = self.unified_config()
        del config["catch_up"]["agents"]["Finch"]["view"]
        self.assertEqual(configure.validate(config, "resume"), [])
        config["catch_up"]["agents"]["Finch"]["access_token"] = "synthetic-secret"
        self.assertTrue(any("credentials" in e for e in configure.validate(config)))

    def test_symlink_config_not_followed(self):
        with tempfile.TemporaryDirectory() as tmp:
            target, link = Path(tmp).resolve() / "target", Path(tmp).resolve() / "config.json"
            target.write_text("original")
            link.symlink_to(target)
            with self.assertRaises(ValueError):
                configure.create_config(link, self.config)
            self.assertEqual(target.read_text(), "original")

    def test_symlink_parent_cannot_escape_selected_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            selected, other = base / "project", base / "other"
            selected.mkdir()
            other.mkdir()
            (selected / ".context-engineering").symlink_to(other, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                configure.create_config(selected / ".context-engineering/config.json", self.config)
            self.assertFalse((other / "config.json").exists())

    def test_nested_credentials_rejected(self):
        self.config["roles"] = {"journal": {"locator": "journal", "api_key": "example"}}
        self.assertTrue(any("credentials" in x for x in configure.validate(self.config)))

    def test_url_credentials_rejected(self):
        self.config["store"] = {"kind": "custom", "root": "https://user:password@example.org", "adapter": "adapter.md"}
        self.assertTrue(any("credential" in x for x in configure.validate(self.config)))

    def test_encoded_and_variant_query_credentials_rejected(self):
        for key in ("apikey", "API-Key", "api%5Fkey", "access_token", "client-secret", "x-api-key"):
            with self.subTest(key=key):
                self.config["store"] = {"kind": "custom", "root": "https://example.org?" + key + "=example", "adapter": "adapter.md"}
                self.assertTrue(any("credential" in x for x in configure.validate(self.config)))
        self.config["store"]["root"] = "https://example.org?tokenization=example"
        self.assertEqual(configure.validate(self.config), [])

    def test_custom_requires_adapter(self):
        with self.assertRaises(ValueError):
            configure.scaffold("custom", "example", "sample")

    def test_notion_root_validation(self):
        for root in ("http://notion.so/example", "https://notion.so.evil.example", "https://example.org"):
            with self.subTest(root=root), self.assertRaises(ValueError):
                configure.scaffold("notion", root, "sample")
        self.assertEqual(configure.scaffold("notion", "https://example.notion.site/project", "sample")["store"]["kind"], "notion")

    def test_pass_requires_evidence(self):
        self.config["verification"]["read"] = "pass"
        self.assertTrue(any("evidence" in x for x in configure.validate(self.config)))

    def test_malformed_types_fail_without_crashing(self):
        variants = [None, [], {"schema_version": True}, {**self.config, "store": {"kind": [], "root": "x"}}, {**self.config, "mode": []}, {**self.config, "verification": {"read": []}}, {**self.config, "policy": {"repair": []}}]
        for value in variants:
            with self.subTest(value=value):
                self.assertTrue(configure.validate(value))

    def test_invalid_budget_and_unknown_role(self):
        self.config["policy"]["candidate_limit"] = True
        self.config["roles"]["secrets"] = {"locator": "x"}
        errors = configure.validate(self.config)
        self.assertTrue(any("positive integer" in x for x in errors))
        self.assertTrue(any("unknown role" in x for x in errors))

    def test_cli_malformed_json_reports_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/configure.py"), "validate", str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "package"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns("dist", "__pycache__", ".context-engineering"))

    def test_deterministic_archives_and_check(self):
        builder.build(self.root)
        first = {p.name: p.read_bytes() for p in (self.root / "dist").iterdir()}
        builder.build(self.root)
        self.assertEqual(first, {p.name: p.read_bytes() for p in (self.root / "dist").iterdir()})
        builder.build(self.root, check=True)

    def test_each_archive_is_self_contained_and_helper_runs(self):
        builder.build(self.root)
        for name in builder.NAMES:
            with zipfile.ZipFile(self.root / "dist" / (name + ".zip")) as z:
                self.assertTrue(all(x.startswith(name + "/") for x in z.namelist()))
                destination = self.root / "unpacked" / name
                z.extractall(destination)
            if name in builder.PRINCIPLES:
                self.assertTrue((destination / name / "SKILL.md").is_file())
                continue
            helper = destination / name / "scripts/configure.py"
            result = subprocess.run([sys.executable, str(helper), "init", "--store", "markdown", "--root", "./sample", "--output", str(destination / "config.json")], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_bundle_includes_rebuild_sources(self):
        builder.build(self.root)
        with zipfile.ZipFile(self.root / "dist/continuity-skills.zip") as z:
            names = set(z.namelist())
            self.assertIn("scripts/build.py", names)
            self.assertIn("tests/test_package.py", names)
            self.assertIn("skills/resume-context/SKILL.md", names)

    def test_project_work_bundles_second_opinion(self):
        builder.build(self.root)
        with zipfile.ZipFile(self.root / "dist/project-work.zip") as z:
            names = set(z.namelist())
            self.assertIn("project-work/references/workflows/second-opinion.md", names)
            self.assertIn("project-work/references/second-opinion.md", names)
            body = z.read("project-work/references/workflows/second-opinion.md").decode()
            self.assertIn("](../second-opinion.md", body)
            self.assertNotIn("](references/", body)
        with zipfile.ZipFile(self.root / "dist/second-opinion.zip") as z:
            names = set(z.namelist())
            self.assertIn("second-opinion/SKILL.md", names)
            self.assertIn("second-opinion/references/second-opinion.md", names)

    def test_renamed_bundle_keeps_original_behavioral_evidence(self):
        builder.build(self.root)
        with zipfile.ZipFile(self.root / "dist/continuity-skills.zip") as z:
            for old_name in ("resume-project-work", "preserve-project-knowledge", "audit-context-integrity"):
                for suffix in ("", "-additional", "-regression"):
                    path = f"evals/results/{old_name}{suffix}.json"
                    self.assertEqual(z.read(path), (self.root / path).read_bytes())
                self.assertFalse(any(path.startswith(f"skills/{old_name}/") for path in z.namelist()))
            for name in ("save", "resume-context", "audit-context"):
                self.assertIn(f"skills/{name}/SKILL.md", z.namelist())

    def test_private_config_is_not_packaged(self):
        private = self.root / ".context-engineering"
        private.mkdir()
        (private / "config.json").write_text('{"private":"do not ship"}')
        builder.build(self.root)
        with zipfile.ZipFile(self.root / "dist/continuity-skills.zip") as z:
            self.assertFalse(any(".context-engineering" in x for x in z.namelist()))

    def test_unrelated_note_or_json_never_enters_bundle(self):
        (self.root / "docs/private.md").write_text("Confidential account information")
        (self.root / "scripts/config.json").write_text('{"customer":"private"}')
        builder.build(self.root)
        with zipfile.ZipFile(self.root / "dist/continuity-skills.zip") as z:
            self.assertNotIn("docs/private.md", z.namelist())
            self.assertNotIn("scripts/config.json", z.namelist())

    def test_unexpected_skill_file_rejected(self):
        (self.root / "skills/resume-context/private.txt").write_text("private")
        with self.assertRaisesRegex(ValueError, "unexpected file"):
            builder.build(self.root)

    def test_symlink_reference_rejected(self):
        target = self.root / "shared/model.md"
        target.unlink()
        target.symlink_to(self.root / "README.md")
        with self.assertRaisesRegex(ValueError, "symlink"):
            builder.build(self.root)

    def test_symlink_output_directory_rejected_before_writes(self):
        other = self.root.parent / "outside"
        other.mkdir()
        (self.root / "dist").symlink_to(other, target_is_directory=True)
        before = (self.root / "skills/resume-context/scripts/configure.py").read_bytes()
        with self.assertRaisesRegex(ValueError, "symlink output"):
            builder.build(self.root)
        self.assertEqual(list(other.iterdir()), [])
        self.assertEqual((self.root / "skills/resume-context/scripts/configure.py").read_bytes(), before)

    def test_private_identifier_rejected(self):
        target = self.root / "shared/model.md"
        target.write_text(target.read_text() + "\n" + "collection://" + "1" * 32)
        with self.assertRaisesRegex(ValueError, "private data"):
            builder.build(self.root)

    def test_broken_reference_rejected(self):
        target = self.root / "shared/model.md"
        target.write_text(target.read_text() + "\n[missing](lost.md)\n")
        with self.assertRaisesRegex(ValueError, "broken reference"):
            builder.build(self.root)

    def test_modified_generated_copy_detected(self):
        builder.build(self.root)
        target = self.root / "skills/resume-context/references/model.md"
        target.write_text("changed")
        with self.assertRaisesRegex(ValueError, "out of date"):
            builder.build(self.root, check=True)


if __name__ == "__main__":
    unittest.main()
