"""Canonical versions, immutable historical modes and real-build assertions."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import release_version as V

SPEC = importlib.util.spec_from_file_location("version_generic_audit", ROOT / "scripts/generic-release.py")
G = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(G)


class ReleaseVersion(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "VERSION").write_text("1.0.0-rc.1\n")
        for name in V.MIRRORS:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            value = {"name": "fixture", "version": "0.1.0-deck.9", "dependencies": {"keep": "1.2.3"}}
            if name.endswith("package-lock.json"):
                value["packages"] = {"": {"name": "fixture", "version": "0.1.0-deck.9"},
                                     "node_modules/keep": {"version": "1.2.3", "integrity": "sha512-preserve"}}
            path.write_text(json.dumps(value, indent=2) + "\n")

    def test_channel_and_tag_come_from_the_same_version(self):
        self.assertEqual(V.contract(self.root), {"version": "1.0.0-rc.1", "tag": "v1.0.0-rc.1", "channel": "preview"})
        (self.root / "VERSION").write_text("1.0.0\n")
        self.assertEqual(V.contract(self.root)["channel"], "stable")
        self.assertEqual(V.require_version(None, self.root), "1.0.0")

    def test_invalid_or_multiline_values_cannot_enter_env_or_tag_commands(self):
        for value in ["v1.0.0", "1.0.0+build", "01.0.0", "1.0.0-rc.01", "1.0.0\nEXTRA=value",
                      "1.0.0\n\n", " 1.0.0", "1.0.0 ", "1.0.0;echo", "$(command)"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                (self.root / "VERSION").write_text(value)
                V.contract(self.root)

    def test_mirrors_are_checked_and_sync_preserves_the_dependency_graph(self):
        with self.assertRaisesRegex(ValueError, "mirror drift"):
            V.check(self.root)
        original = {name: json.loads((self.root / name).read_bytes()) for name in V.MIRRORS}
        self.assertEqual(V.sync(self.root)["version"], "1.0.0-rc.1")
        for name in V.MIRRORS:
            changed = json.loads((self.root / name).read_bytes())
            self.assertEqual(changed["version"], "1.0.0-rc.1")
            changed["version"] = original[name]["version"]
            if name.endswith("package-lock.json"):
                self.assertEqual(changed["packages"][""]["version"], "1.0.0-rc.1")
                changed["packages"][""]["version"] = original[name]["packages"][""]["version"]
            self.assertEqual(changed, original[name])
        before = {name: (self.root / name).read_bytes() for name in V.MIRRORS}
        V.sync(self.root)
        self.assertEqual(before, {name: (self.root / name).read_bytes() for name in V.MIRRORS})
        proposal = V.mirrored_bytes(self.root, version="1.0.0")
        self.assertEqual(json.loads(proposal[V.MIRRORS[0]])["version"], "1.0.0")
        self.assertEqual(V.read_version(self.root), "1.0.0-rc.1")
        self.assertEqual(before, {name: (self.root / name).read_bytes() for name in V.MIRRORS})

    def test_malformed_second_mirror_does_not_partially_change_first(self):
        first = self.root / V.MIRRORS[0]
        before = first.read_bytes()
        (self.root / V.MIRRORS[1]).write_text("{}")
        with self.assertRaises(ValueError):
            V.sync(self.root)
        self.assertEqual(first.read_bytes(), before)

    def test_linked_version_or_mirrors_are_refused(self):
        path = self.root / "VERSION"
        path.unlink()
        path.symlink_to(ROOT / "VERSION")
        with self.assertRaisesRegex(ValueError, "linked"):
            V.contract(self.root)

    def test_explicit_build_version_must_match_canonical_source(self):
        self.assertEqual(V.require_version("1.0.0-rc.1", self.root), "1.0.0-rc.1")
        for value in ("0.1.0-deck.9", "1.0.0", "1.0.0-rc.2"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "differs"):
                V.require_version(value, self.root)

    def test_audit_candidate_mode_requires_its_selected_source_version(self):
        rev = "a" * 40
        with patch.object(G, "git_file", return_value=b"1.0.0-rc.1\n") as source:
            self.assertEqual(G.artifact_version("1.0.0-rc.1", rev, True)["tag"], "v1.0.0-rc.1")
            source.assert_called_with(rev, "VERSION")
            for value in ("1.0.0", "1.0.0-rc.2", "0.0.0-dev.gaaaaaaa"):
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "differs"):
                    G.artifact_version(value, rev, True)
        with patch.object(G, "git_file", return_value=b"1.0.0\n"):
            self.assertEqual(G.artifact_version("1.0.0", rev, True)["channel"], "stable")

    def test_snapshot_mode_is_still_revision_bound_and_never_accepts_a_release(self):
        rev = "a" * 40
        self.assertEqual(G.artifact_version("0.0.0-dev.gaaaaaaa", rev)["channel"], "preview")
        for version in ("1.0.0-rc.1", "1.0.0", "0.0.0-dev.gbbbbbbb"):
            with self.subTest(version=version), self.assertRaisesRegex(ValueError, "Revision-bound"):
                G.artifact_version(version, rev)

    def test_cli_emits_safe_env_and_build_refuses_stale_version_before_mutation(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/release-version.py"), "show",
                                 "--repository-root", str(self.root), "--format", "env"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("DECKYSTREAM_RUNTIME=dist/deckystream-deck_1.0.0-rc.1_linux_amd64.tar.gz\n", result.stdout)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "must-not-exist"
            result = subprocess.run([sys.executable, str(ROOT / "scripts/package-bootstrap.py"),
                                     "--version", "0.1.0-deck.9", "--output", str(output)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("differs from checked-out VERSION", result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
