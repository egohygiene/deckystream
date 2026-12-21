"""Check current user entry points without contacting either repository."""
import json
from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[2]


class RecoveryLinks(unittest.TestCase):
    def test_current_guides_do_not_depend_on_obsgod_hosting(self):
        # Historical receipts, migration fixtures and issue IDs retain their origins.
        for name in (
            "README.md", "SUPPORT.md", "docs/README.md", "docs/getting-started.md",
            "docs/steam-deck.md", "docs/steam-deck-qualification.md", "docs/installer-delivery.md",
            "docs/cleanup-recovery.md", "docs/legacy-cleanup-kit.md", "docs/cli-usage.md",
            "docs/api-v1.md", "docs/generic-cli-distribution.md", "docs/destination-readiness.md",
        ):
            with self.subTest(name=name):
                text = (ROOT / name).read_text().lower()
                self.assertNotIn("github.com/szmyty/obsgod", text)
                self.assertNotIn("github.com/repos/szmyty/obsgod", text)
                self.assertNotIn("raw.githubusercontent.com/szmyty/obsgod", text)

    def test_documented_examples_match_the_source_identity(self):
        product = json.loads((ROOT / "product.json").read_text())
        self.assertEqual(product["repository"], "egohygiene/deckystream")
        self.assertEqual(product["compatibility"]["plugin_directory"], "deckystream")
        # The migration rehearsal deliberately stages a different owner. Pin only
        # the actual checked-in updater and keep its reusable suite portable.
        updater = runpy.run_path(str(ROOT / "steamdeck/releases.py"))
        self.assertEqual(updater["REPOSITORY"], product["repository"])
        module = "github.com/" + product["repository"]
        self.assertEqual((ROOT / "go.mod").read_text().splitlines()[0], "module " + module)
        for name in ("docs/api-v1.md", "examples/api-client/main.go"):
            self.assertIn('"' + module + '/pkg/api/v1"', (ROOT / name).read_text())
