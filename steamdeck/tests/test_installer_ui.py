"""Focused presentation checks; these do not exercise a real Deck installation."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest import mock

SOURCE = Path(__file__).resolve().parents[1] / "installer_ui.py"
spec = importlib.util.spec_from_file_location("staged_installer_ui", SOURCE)
UI = importlib.util.module_from_spec(spec)
spec.loader.exec_module(UI)
PLAN = ("prerequisites", "download", "verification", "installation")
REVISION = "a" * 40


class TTY(io.StringIO):
    def isatty(self):
        return True


class BrokenOutput(TTY):
    def write(self, value):
        raise BrokenPipeError("closed terminal")


class UnreadableInput:
    def read(self, *args):
        raise AssertionError("presentation must not consume consent stdin")

    def readline(self, *args):
        raise AssertionError("presentation must not consume consent stdin")


class InstallerPresentation(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="installer-presentation-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def terminal(self, *, output=None, **kwargs):
        output = io.StringIO() if output is None else output
        terminal = UI.Terminal(PLAN, stream=output, environ={}, **kwargs)
        terminal.identity("1.0.0-rc.1", "preview", REVISION)
        self.addCleanup(terminal.close)
        return terminal, output

    def events(self, path):
        return [json.loads(line) for line in path.read_text().splitlines()]

    def test_plain_run_has_bounded_stages_and_exact_final_identity(self):
        terminal, output = self.terminal(plain=True)
        terminal.banner()
        terminal.start("prerequisites")
        terminal.result("prerequisites", "already-ready")
        terminal.start("download")
        terminal.result("download")
        terminal.result("verification", "completed")
        terminal.result("installation", "skipped")
        terminal.finish("verified-only")
        text = output.getvalue()
        self.assertIn("deckystream", text)
        self.assertIn("[1/4] Desktop Mode prerequisites", text)
        self.assertIn("[ready] Desktop Mode prerequisites - already ready", text)
        self.assertIn("[skip] Verified installer handoff - not requested", text)
        self.assertIn("No runtime package code or Decky operation was executed.", text)
        self.assertIn("1.0.0-rc.1 | preview | source " + REVISION, text)
        self.assertNotIn("\033", text)
        self.assertTrue(text.isascii())

    def test_only_capable_tty_uses_cyan_violet_and_resets(self):
        terminal, output = self.terminal(output=TTY())
        terminal.banner()
        terminal.start("download")
        text = output.getvalue()
        self.assertIn("\033[36m", text)
        self.assertIn("\033[35m", text)
        self.assertEqual(text.count("\033[0m"), text.count("\033[36m") + text.count("\033[35m"))

    def test_no_color_plain_dumb_and_redirected_output_remain_readable(self):
        cases = [(TTY(), {"NO_COLOR": ""}, False), (TTY(), {"TERM": "dumb"}, False),
                 (TTY(), {"TERM": "xterm-256color"}, True), (io.StringIO(), {}, False)]
        for output, environment, plain in cases:
            with self.subTest(environment=environment, plain=plain):
                terminal = UI.Terminal(PLAN, stream=output, environ=environment, plain=plain)
                terminal.banner()
                terminal.start("download")
                self.assertNotIn("\033", output.getvalue())
                self.assertIn("[2/4] Runtime download", output.getvalue())

    def test_presentation_does_not_read_or_replace_consent_stdin(self):
        incoming = UnreadableInput()
        with mock.patch.object(sys, "stdin", incoming):
            terminal, _ = self.terminal(output=TTY())
            terminal.banner()
            terminal.start("prerequisites")
            terminal.result("prerequisites")
            terminal.finish("ready-to-install")
            self.assertIs(sys.stdin, incoming)

    def test_private_log_records_fixed_fields_without_teeing_child_output(self):
        terminal, output = self.terminal()
        self.assertTrue(terminal.attach_log(self.root))
        fake_key = "MUST_NOT_LOG_STREAM_KEY"
        fake_setup = "http://127.0.0.1:12345/#MUST_NOT_LOG_SETUP_TOKEN"
        print(fake_setup, fake_key, file=output)  # An inherited child's visible terminal output.
        terminal.start("download")
        terminal.result("download")
        terminal.finish("installed")
        text = terminal.log_path.read_text()
        self.assertNotIn(fake_key, text)
        self.assertNotIn(fake_setup, text)
        self.assertNotIn("127.0.0.1", text)
        self.assertEqual(stat.S_IMODE(terminal.log_path.stat().st_mode), 0o600)
        rows = self.events(terminal.log_path)
        self.assertEqual(rows[-1]["outcome"], "installed")
        self.assertEqual(set(rows[-1]), {"schema_version", "kind", "stage", "outcome", "version", "channel", "revision"})

    def test_secrets_in_environment_are_not_log_inputs(self):
        terminal = UI.Terminal(PLAN, stream=io.StringIO(), environ={"TOKEN": "ENV_SECRET", "PASSWORD": "ENV_PASSWORD"})
        self.addCleanup(terminal.close)
        self.assertTrue(terminal.attach_log(self.root))
        terminal.finish("failed")
        self.assertNotIn("ENV_", terminal.log_path.read_text())

    def test_unknown_inputs_cannot_enter_console_or_log(self):
        terminal, output = self.terminal()
        terminal.attach_log(self.root)
        secret = "SECRET_ARGUMENT_SHOULD_NOT_APPEAR"
        for operation in [lambda: terminal.start(secret), lambda: terminal.result("download", secret),
                          lambda: terminal.finish(secret), lambda: terminal.explain(secret),
                          lambda: terminal.diagnostic(secret), lambda: terminal.identity(secret + "\033", "preview", REVISION)]:
            with self.assertRaises(ValueError):
                operation()
        self.assertNotIn(secret, output.getvalue())
        self.assertNotIn(secret, terminal.log_path.read_text())

    def test_invalid_or_duplicate_stage_plans_refuse_before_output(self):
        for plan in [(), ("download", "download"), ("not-a-stage",), ("download", "raw error text")]:
            output = io.StringIO()
            with self.assertRaises(ValueError):
                UI.Terminal(plan, stream=output)
            self.assertEqual(output.getvalue(), "")

    def test_log_write_failure_keeps_the_real_installed_outcome(self):
        terminal, output = self.terminal()
        self.assertTrue(terminal.attach_log(self.root))
        with mock.patch.object(UI.os, "write", side_effect=OSError("private raw error TOKEN")):
            terminal.finish("installed")
        self.assertEqual(terminal.final_outcome, "installed")
        self.assertIn("[installed] Installation completed.", output.getvalue())
        self.assertIn("actual installation outcome is unchanged", output.getvalue())
        self.assertNotIn("[failed]", output.getvalue())
        self.assertNotIn("TOKEN", output.getvalue())
        self.assertFalse(terminal.log_available)

    def test_closed_stdout_does_not_replace_the_engine_outcome(self):
        terminal, _ = self.terminal(output=BrokenOutput())
        self.assertTrue(terminal.attach_log(self.root))
        terminal.finish("installed")
        self.assertEqual(terminal.final_outcome, "installed")
        self.assertEqual(self.events(terminal.log_path)[-1]["outcome"], "installed")

    def test_partial_log_writes_finish_complete_json_records(self):
        terminal, _ = self.terminal()
        real_write = os.write
        with mock.patch.object(UI.os, "write", side_effect=lambda descriptor, data: real_write(descriptor, data[:7])):
            self.assertTrue(terminal.attach_log(self.root))
            terminal.finish("installed")
        self.assertEqual(self.events(terminal.log_path)[-1]["outcome"], "installed")

    def test_event_limit_is_bounded_warns_once_and_never_changes_installation(self):
        terminal, output = self.terminal()
        with mock.patch.object(UI, "MAX_LOG_EVENTS", 2):
            self.assertTrue(terminal.attach_log(self.root))
            for _ in range(5):
                terminal.start("download")
                terminal.result("download")
            terminal.finish("installed")
        self.assertEqual(len(self.events(terminal.log_path)), 2)
        self.assertEqual(output.getvalue().count("actual installation outcome is unchanged"), 1)
        self.assertEqual(terminal.final_outcome, "installed")

    def test_byte_limit_preserves_complete_existing_records(self):
        terminal, _ = self.terminal()
        with mock.patch.object(UI, "MAX_LOG_BYTES", 500):
            terminal.attach_log(self.root)
            for _ in range(5):
                terminal.start("download")
                terminal.result("download")
        self.assertLessEqual(terminal.log_path.stat().st_size, 500)
        self.assertGreater(len(self.events(terminal.log_path)), 0)

    def test_existing_file_symlink_and_hardlink_are_preserved(self):
        for kind in ("ordinary", "symlink", "hardlink"):
            directory = self.root / kind
            directory.mkdir(mode=0o700)
            sentinel = directory / "keep"
            sentinel.write_text("preserve existing user file")
            destination = directory / UI.LOG_NAME
            if kind == "ordinary":
                destination.write_bytes(sentinel.read_bytes())
            elif kind == "symlink":
                destination.symlink_to(sentinel)
            else:
                os.link(sentinel, destination)
            terminal, _ = self.terminal()
            self.assertFalse(terminal.attach_log(directory))
            self.assertEqual(sentinel.read_text(), "preserve existing user file")
            self.assertEqual(destination.read_text(), "preserve existing user file")

    def test_nonprivate_and_linked_directories_refuse_without_new_files(self):
        target = self.root / "target"
        target.mkdir(mode=0o700)
        linked = self.root / "linked"
        linked.symlink_to(target, target_is_directory=True)
        shared = self.root / "shared"
        shared.mkdir(mode=0o755)
        shared.chmod(0o755)
        for path in (linked, shared, self.root / "missing", Path("relative")):
            terminal, _ = self.terminal()
            self.assertFalse(terminal.attach_log(path))
        self.assertEqual(list(target.iterdir()), [])
        self.assertEqual(list(shared.iterdir()), [])

    def test_unsafe_terminal_control_in_log_directory_is_never_printed(self):
        terminal, output = self.terminal()
        unsafe = self.root / "unsafe\033[31msecret"
        self.assertFalse(terminal.attach_log(unsafe))
        self.assertNotIn("secret", output.getvalue())
        self.assertNotIn("\033", output.getvalue())

    def test_verbose_diagnostics_are_fixed_and_separate_from_normal_output(self):
        quiet, output = self.terminal()
        quiet.diagnostic("verification-only")
        self.assertNotIn("detail:", output.getvalue())
        verbose, output = self.terminal(verbose=True)
        verbose.diagnostic("verification-only")
        self.assertIn("detail: Verification does not load runtime package code", output.getvalue())

    def test_decline_interruption_and_setup_failure_do_not_claim_full_completion(self):
        for outcome in ("declined", "interrupted", "failed", "installed-setup-failed"):
            terminal, output = self.terminal()
            terminal.finish(outcome)
            self.assertEqual(terminal.final_outcome, outcome)
            self.assertNotIn("[installed] Installation completed.", output.getvalue())
            self.assertNotIn("Nothing was installed.", output.getvalue())
            self.assertIn("rerun" if outcome != "installed-setup-failed" else "Reopen", output.getvalue().lower() if outcome != "installed-setup-failed" else output.getvalue())

    def test_repeated_inflight_stage_does_not_create_a_spinner_or_log_flood(self):
        terminal, output = self.terminal()
        terminal.attach_log(self.root)
        for _ in range(20):
            terminal.start("download")
        self.assertEqual(output.getvalue().count("[2/4] Runtime download"), 1)
        self.assertEqual(len(self.events(terminal.log_path)), 2)


if __name__ == "__main__":
    unittest.main()
