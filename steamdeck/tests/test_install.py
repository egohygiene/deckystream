"""Installer boundary regressions for XDG, disk exhaustion and updater imports."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install


class ProductInstallBoundaries(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name) / "home"
        self.home.mkdir()
        self.package = Path(self.temp.name) / "package"
        self.package.mkdir()
        names = {"deckystream", "setup.py", "bridge.py", "setup.html", "setup.js", "setup.css", "uninstall.py", "deckystream-decky.zip", "LICENSE", "THIRD_PARTY_NOTICES.md", "STEAM-DECK.md"}
        for name in names:
            (self.package / name).write_text("fixture " + name)
        self.manifest = {"version": "0.1.0-test", "files": {name: hashlib.sha256((self.package / name).read_bytes()).hexdigest() for name in names}}
        (self.package / "manifest.json").write_text(json.dumps(self.manifest))
        self.env = patch.dict(os.environ, {"HOME": str(self.home), "XDG_DATA_HOME": "", "XDG_CONFIG_HOME": "", "XDG_STATE_HOME": "", "XDG_CACHE_HOME": ""})
        self.env.start()
        self.root = patch.object(install, "ROOT", self.package)
        self.root.start()

    def tearDown(self):
        self.root.stop()
        self.env.stop()
        self.temp.cleanup()

    def test_fresh_custom_data_home_contains_application_and_shortcut(self):
        data = self.home / "custom data"
        with patch.dict(os.environ, {"XDG_DATA_HOME": str(data)}), contextlib.redirect_stdout(io.StringIO()):
            current = install.install(launch=False, with_decky=False)
        self.assertEqual(current, data / "deckystream/current")
        self.assertTrue((data / "applications/deckystream-setup.desktop").exists())
        self.assertFalse((self.home / ".local/share/deckystream").exists())

    def test_presentation_failure_cannot_rollback_actual_app_activation(self):
        class UnavailablePresentation:
            def __getattr__(self, name):
                def broken(*args):
                    raise OSError("presentation is unavailable")
                return broken
        with contextlib.redirect_stdout(io.StringIO()):
            current = install.install(launch=False, with_decky=False, presentation=UnavailablePresentation())
        self.assertEqual(current, self.home / ".local/share/deckystream/current")
        self.assertTrue(current.is_symlink())
        self.assertEqual((current / "manifest.json").read_text(), (self.package / "manifest.json").read_text())

    def test_closed_stdout_after_actual_activation_keeps_cli_success(self):
        class ClosedOutput(io.StringIO):
            def write(self, value):
                raise BrokenPipeError("closed terminal")
        with contextlib.redirect_stdout(ClosedOutput()):
            code = install.main(["--app-only", "--no-launch", "--plain"])
        self.assertEqual(code, 0)
        current = self.home / ".local/share/deckystream/current"
        self.assertTrue(current.is_symlink())
        self.assertEqual((current / "manifest.json").read_text(), (self.package / "manifest.json").read_text())
        self.assertFalse((current.parent / "installation-recovery.json").exists())

    def test_setup_spawn_error_keeps_actual_installed_state_and_internal_partial_code(self):
        for arguments, expected in (([], 1), (["--bootstrap-progress-v1"], 3)):
            with self.subTest(arguments=arguments):
                stdout, stderr = io.StringIO(), io.StringIO()
                with patch.object(install.subprocess, "run", side_effect=OSError("PRIVATE_SPAWN_DETAIL")), \
                        contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    code = install.main(["--app-only", "--plain"] + arguments)
                self.assertEqual(code, expected)
                self.assertTrue((self.home / ".local/share/deckystream/current").is_symlink())
                self.assertIn("[setup failed]", stdout.getvalue())
                self.assertIn("Files were installed", stderr.getvalue())
                self.assertNotIn("PRIVATE_SPAWN_DETAIL", stdout.getvalue() + stderr.getvalue())

    def test_old_location_kept_when_xdg_data_changes_without_implicit_migration(self):
        with contextlib.redirect_stdout(io.StringIO()):
            original = install.install(launch=False, with_decky=False)
        with patch.dict(os.environ, {"XDG_DATA_HOME": str(self.home / "custom data")}), contextlib.redirect_stdout(io.StringIO()):
            current = install.install(launch=False, with_decky=False)
        self.assertEqual(current, original)
        self.assertFalse((self.home / "custom data/deckystream").exists())

    def test_insufficient_space_precedes_activation_or_plugin_replacement(self):
        with patch.object(install.shutil, "disk_usage", return_value=SimpleNamespace(free=0)), self.assertRaisesRegex(RuntimeError, "free space"):
            install.install(launch=False, with_decky=False)
        self.assertFalse((self.home / ".local/share/deckystream/current").exists())
        self.assertFalse((self.home / ".local/bin/deckystream").exists())

    def test_symlinked_parent_inside_home_is_also_refused(self):
        destination = self.home / "actual-local"
        destination.mkdir()
        (self.home / ".local").symlink_to(destination)
        with self.assertRaisesRegex(RuntimeError, "symlinked"):
            install.install(launch=False, with_decky=False)
        self.assertEqual(list(destination.iterdir()), [])

    def test_xdg_symlink_back_to_home_is_refused_before_install(self):
        link = self.home / "data-link"
        link.symlink_to(self.home)
        with patch.dict(os.environ, {"XDG_DATA_HOME": str(link)}), self.assertRaisesRegex(RuntimeError, "symlinked"):
            install.install(launch=False, with_decky=False)
        self.assertFalse((self.home / "deckystream").exists())

    def test_malformed_output_status_never_allows_install(self):
        for state in [None, [], {"ok": True, "state": "stopped"}, {"ok": True, "state": "stopped", "stream": []}, {"ok": True, "state": "stopped", "recording": []}]:
            bridge = Mock()
            bridge.run_cli.return_value = state
            with self.assertRaises(RuntimeError):
                install.require_idle(bridge, close=True)
            self.assertEqual([x.args[0] for x in bridge.run_cli.call_args_list], ["status"])

    def test_replay_and_missing_legacy_replay_state_block_running_obs_update(self):
        idle = {"ok": True, "state": "stopped", "stream": {"active": False},
                "recording": False, "output_known": True, "process": "running"}
        for media in [None, [], {}, {"known": False, "replay_active": False}, {"known": True, "replay_active": True}]:
            bridge = Mock()
            bridge.run_cli.return_value = {**idle, **({"media": media} if media is not None else {})}
            with self.subTest(media=media), self.assertRaises(RuntimeError):
                install.require_idle(bridge, close=True)
            self.assertEqual([x.args[0] for x in bridge.run_cli.call_args_list], ["status"])
        bridge = Mock()
        bridge.run_cli.return_value = {**idle, "media": {"known": True, "replay_active": False,
            "recording": {"active": False, "paused": False}}}
        install.require_idle(bridge)

    def test_old_updater_imports_new_modules_without_sys_path_or_stale_helpers(self):
        # Reproduce importlib loading from a published updater directory. The
        # downloaded installer must bind its OWN helper modules, not sys.path.
        code = """
import importlib.util, pathlib, sys, types
sys.modules['paths'] = types.SimpleNamespace(app_directories=lambda *a: (_ for _ in ()).throw(RuntimeError('stale helper')))
sys.modules['product'] = types.SimpleNamespace(DISPLAY_NAME='stale product')
for name in ['install', 'update', 'uninstall']:
    path = pathlib.Path(sys.argv[1]) / (name + '.py')
    spec = importlib.util.spec_from_file_location('downloaded_' + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.app_directories(pathlib.Path(sys.argv[2]), {})[0] == pathlib.Path(sys.argv[2]) / '.local/share/deckystream'
    if hasattr(module, 'DISPLAY_NAME'): assert module.DISPLAY_NAME == 'deckystream'
"""
        result = subprocess.run([sys.executable, "-I", "-c", code, str(ROOT), str(self.home)], cwd=self.home, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_install_and_control_locks_refuse_public_hardlinked_or_nonregular_files(self):
        base = self.home / ".local/share/deckystream"
        state = self.home / ".local/state/deckystream"
        for path in (base, state):
            install.owned_directory(path, self.home)
        for name, path, lease in (
                ("install", base / "install.lock", lambda: install.installation_lock(base)),
                ("control", state / "control.lock", lambda: install.control_lock(self.home))):
            for kind in ("public", "hardlink", "fifo"):
                with self.subTest(name=name, kind=kind):
                    if kind == "fifo":
                        os.mkfifo(path, 0o600)
                    else:
                        path.write_text("preserved lock identity")
                        path.chmod(0o644 if kind == "public" else 0o600)
                        if kind == "hardlink":
                            os.link(path, path.with_suffix(".other"))
                    with self.assertRaisesRegex(RuntimeError, "lease is unsafe"):
                        with lease():
                            self.fail("unsafe lease was acquired")
                    if kind != "fifo":
                        self.assertEqual(path.read_text(), "preserved lock identity")
                    path.unlink()
                    path.with_suffix(".other").unlink(missing_ok=True)

    def test_replaced_lock_inode_is_refused_before_installation_can_proceed(self):
        base = self.home / ".local/share/deckystream"
        install.owned_directory(base, self.home)
        path = base / "install.lock"
        original = install.fcntl.flock

        def replace_after_acquiring(lock, operation):
            original(lock, operation)
            path.unlink()
            path.write_text("replacement preserved")
            path.chmod(0o600)

        with patch.object(install.fcntl, "flock", side_effect=replace_after_acquiring), \
                self.assertRaisesRegex(RuntimeError, "lease changed"):
            with install.installation_lock(base):
                self.fail("changed lock inode was accepted")
        self.assertEqual(path.read_text(), "replacement preserved")

    def test_official_decky_guide_requires_operator_consent(self):
        with patch.object(install.shutil, "which", return_value="kdialog"), patch.object(install.subprocess, "run") as dialog, patch.object(install.webbrowser, "open", return_value=True) as opened:
            dialog.return_value.returncode = 1
            self.assertFalse(install.offer_decky_guide("https://decky.xyz/"))
            opened.assert_not_called()
            dialog.return_value.returncode = 0
            self.assertTrue(install.offer_decky_guide("https://decky.xyz/"))
            opened.assert_called_once_with("https://decky.xyz/")


if __name__ == "__main__":
    unittest.main()
