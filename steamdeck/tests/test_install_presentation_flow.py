"""CLI outcome classification around the existing installer; no real install."""
import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("installer_presentation_flow", ROOT / "install.py")
I = importlib.util.module_from_spec(spec)
spec.loader.exec_module(I)


class InstallerPresentationFlow(unittest.TestCase):
    def run_main(self, arguments, error=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(I, "install", side_effect=error) as engine, \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = I.main(arguments)
        return code, engine, stdout.getvalue(), stderr.getvalue()

    def test_default_public_success_and_failure_still_use_zero_or_one(self):
        code, engine, output, _ = self.run_main(["--plain", "--no-launch"])
        self.assertEqual(code, 0)
        self.assertIn("deckystream", output)
        self.assertIn("[installed]", output)
        self.assertFalse(engine.call_args.kwargs["launch"])
        self.assertIsNotNone(engine.call_args.kwargs["presentation"])
        self.assertNotIn("\033", output)
        for error in (I.DependencyDeclined("Dependency installation was not approved."),
                      I.SetupLaunchError("Files were installed, but setup failed."),
                      RuntimeError("A guarded prerequisite refused."), KeyboardInterrupt()):
            with self.subTest(error=type(error).__name__):
                code, _, _, _ = self.run_main(["--plain"], error)
                self.assertEqual(code, 1)

    def test_internal_codes_require_explicit_negotiation(self):
        for error, expected, label in ((I.DependencyDeclined("Not approved."), 2, "[declined]"),
                                      (I.SetupLaunchError("Files were installed; setup failed."), 3, "[setup failed]"),
                                      (KeyboardInterrupt(), 130, "[interrupted]")):
            with self.subTest(expected=expected):
                code, _, output, _ = self.run_main(["--plain", "--bootstrap-progress-v1"], error)
                self.assertEqual(code, expected)
                self.assertIn(label, output)
                self.assertNotIn("[installed] Installation completed.", output)

    def test_app_only_success_never_claims_a_verified_decky_install(self):
        code, engine, output, _ = self.run_main(["--plain", "--app-only", "--no-launch"])
        self.assertEqual(code, 0)
        self.assertFalse(engine.call_args.kwargs["with_decky"])
        self.assertIn("Decky was not installed or verified", output)
        self.assertNotIn("[installed] Installation completed.", output)

    def test_setup_failure_keeps_the_installed_partial_outcome(self):
        code, _, output, error = self.run_main(["--plain"], I.SetupLaunchError("Files were installed; browser could not start."))
        self.assertEqual(code, 1)
        self.assertIn("App files were installed", output)
        self.assertIn("Reopen deckystream Setup", output)
        self.assertIn("Files were installed", error)
        self.assertNotIn("Nothing was installed", output + error)

    def test_main_does_not_replace_or_read_the_callers_stdin(self):
        class Unreadable:
            def read(self, *args):
                raise AssertionError("presentation consumed stdin")
            def readline(self, *args):
                raise AssertionError("presentation consumed stdin")
        incoming = Unreadable()
        with patch.object(sys, "stdin", incoming):
            code, _, _, _ = self.run_main(["--plain", "--no-launch"])
            self.assertEqual(code, 0)
            self.assertIs(sys.stdin, incoming)

    def test_cosmetic_no_banner_flag_does_not_change_engine_arguments(self):
        code, engine, output, _ = self.run_main(["--plain", "--no-banner", "--no-launch"])
        self.assertEqual(code, 0)
        self.assertNotIn("your game. your stream.", output)
        self.assertTrue(engine.call_args.kwargs["with_decky"])
        self.assertIsNone(engine.call_args.kwargs["recovery_plugin_version"])
        self.assertIsNone(engine.call_args.kwargs["expected_plugin_version"])


if __name__ == "__main__":
    unittest.main()
