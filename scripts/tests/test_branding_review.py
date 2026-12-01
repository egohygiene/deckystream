"""Exercise actual selected-art integrity without Inkscape, network or approval."""
from contextlib import contextmanager
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("branding_review", ROOT / "scripts/review-branding.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class BrandingReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="branding-review-fixture-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        manifest = json.loads((ROOT / review.MANIFEST).read_text())
        proposal = json.loads((ROOT / review.PROPOSAL).read_text())
        paths = set(manifest["sources"]) | {
            review.PROPOSAL, "scripts/review-branding.py", "README.md",
            ".identity/governance/provenance.json", "steamdeck/decky/src/aurora-brand.mjs",
            "site/assets/brand-icon.png", "site/assets/brand-hero.png",
        } | {row["path"] for row in proposal["notices"]}
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT / review.KIT).rglob("*") if path.is_file())
        # Copy only the audit's explicit inputs and kit, not the checkout/toolchain.
        for name in paths:
            target = cls.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    @contextmanager
    def changed(self, name, content):
        path = self.root / name
        before = path.read_bytes()
        path.write_bytes(content)
        try:
            yield
        finally:
            path.write_bytes(before)

    @contextmanager
    def proposal(self, change):
        value = json.loads((self.root / review.PROPOSAL).read_text())
        change(value)
        with self.changed(review.PROPOSAL, json.dumps(value).encode()):
            yield

    def test_actual_repository_runs_offline_and_without_a_rasterizer(self):
        with patch("subprocess.run", side_effect=AssertionError("external process")), \
                patch("urllib.request.urlopen", side_effect=AssertionError("network")), \
                patch("socket.socket", side_effect=AssertionError("network")):
            result = review.audit(ROOT)
        self.assertEqual(result["outcome"], "passed")
        self.assertEqual(len(result["artwork"]), 3)
        self.assertEqual(len(result["artifacts"]), 38)
        self.assertEqual(len(result["notices"]), 7)
        self.assertEqual(result["proposalStatus"], "proposed-owner-review")
        self.assertIsNone(result["ownerApproval"])
        self.assertEqual(result["sourceSHA256"], review.audit(ROOT)["sourceSHA256"])

    def test_migration_identity_change_cannot_reuse_an_older_export_receipt(self):
        name = ".identity/identity.json"
        value = json.loads((self.root / name).read_text())
        value["project"]["tagline"] = "A newly changed source fact"
        with self.changed(name, json.dumps(value).encode()):
            with self.assertRaisesRegex(ValueError, "export source drift: .identity/identity.json"):
                review.audit(self.root)

    def test_selected_master_tampering_does_not_reuse_original_rights_or_exports(self):
        name = ".identity/candidates/aurora/mark.svg"
        with self.changed(name, (self.root / name).read_bytes() + b"\n"):
            with self.assertRaisesRegex(ValueError, "Selected artwork drift"):
                review.audit(self.root)

    def test_export_file_tampering_is_rejected(self):
        name = review.KIT + "docs/wordmark.svg"
        with self.changed(name, (self.root / name).read_bytes() + b"\n"):
            with self.assertRaisesRegex(ValueError, "Selected export drift: docs/wordmark.svg"):
                review.audit(self.root)

    def test_rehashing_a_changed_export_does_not_make_the_download_match(self):
        name = review.KIT + "docs/wordmark.svg"
        payload = (self.root / name).read_bytes() + b"\n"
        manifest = json.loads((self.root / review.MANIFEST).read_text())
        manifest["outputs"]["docs/wordmark.svg"] = {
            "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
        with self.changed(name, payload), self.changed(review.MANIFEST, review.encoded(manifest)):
            with self.assertRaisesRegex(ValueError, "archive member drift"):
                review.audit(self.root)

    def test_archive_payload_tampering_is_rejected(self):
        path = review.KIT + review.FULL_ZIP
        buffer = io.BytesIO()
        with zipfile.ZipFile(self.root / path) as source, zipfile.ZipFile(buffer, "w") as target:
            for info in source.infolist():
                raw = source.read(info)
                target.writestr(info, raw + b"changed" if info.filename.endswith("docs/wordmark.svg") else raw)
        with self.changed(path, buffer.getvalue()):
            with self.assertRaisesRegex(ValueError, "archive member drift: docs/wordmark.svg"):
                review.audit(self.root)

    def test_coordinated_export_manifest_and_download_rewrite_cannot_change_geometry(self):
        name = "docs/wordmark.svg"
        payload = (self.root / review.KIT / name).read_bytes() + b"\n"
        manifest = json.loads((self.root / review.MANIFEST).read_text())
        manifest["outputs"][name] = {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
        manifest_bytes = review.encoded(manifest)
        files = {path: (self.root / review.KIT / path).read_bytes() for path in manifest["outputs"]}
        files[name] = payload
        files["aurora-manifest.json"] = manifest_bytes
        helper = review.module(self.root, "generate-brand-kit")
        archive = helper.deterministic_zip(files, "deckystream-aurora-kit")
        with self.changed(review.KIT + name, payload), \
                self.changed(review.MANIFEST, manifest_bytes), \
                self.changed(review.KIT + review.FULL_ZIP, archive):
            with self.assertRaisesRegex(ValueError, "source-to-export semantic drift: docs/wordmark.svg"):
                review.audit(self.root)

    def test_site_projection_tampering_is_rejected(self):
        name = "site/assets/brand-icon.png"
        with self.changed(name, b"unrelated image"):
            with self.assertRaisesRegex(ValueError, "Site brand projection drift"):
                review.audit(self.root)

    def test_ui_digest_alone_cannot_vouch_for_a_different_embedded_vector(self):
        name = "steamdeck/decky/src/aurora-brand.mjs"
        raw = (self.root / name).read_bytes().replace(b"%3Csvg", b"%3Cother", 1)
        with self.changed(name, raw):
            with self.assertRaisesRegex(ValueError, "Bundled compact mark differs"):
                review.audit(self.root)

    def test_original_copyright_and_dependency_notices_cannot_drift_silently(self):
        name = "LICENSE"
        with self.changed(name, (self.root / name).read_bytes().replace(b"Christian", b"Someone")):
            with self.assertRaisesRegex(ValueError, "Retained license or attribution drift"):
                review.audit(self.root)

    def test_proposal_cannot_claim_owner_approval(self):
        with self.proposal(lambda value: value.update(ownerApproval={"status": "approved"})):
            with self.assertRaisesRegex(ValueError, "Proposed branding cannot claim owner approval"):
                review.audit(self.root)

    def test_proposed_individual_artwork_cannot_claim_human_approval(self):
        def invented(value):
            value["artwork"][0]["humanApproval"] = {"status": "approved"}
        with self.proposal(invented):
            with self.assertRaisesRegex(ValueError, "Proposed artwork cannot claim human approval"):
                review.audit(self.root)

    def test_later_actual_review_can_be_recorded_without_a_permanent_null_policy(self):
        name = "owner-decision-test-fixture.md"
        evidence = self.root / name
        evidence.write_text("Test fixture only; not a real approval or rights grant.\n")
        try:
            def accepted(value):
                value["status"] = "accepted-owner-review"
                value["ownerApproval"] = {
                    "reviewedBy": "fixture-owner", "reviewedAt": "2026-12-01T00:00:00Z", "evidence": name}
            with self.proposal(accepted):
                result = review.audit(self.root)
                self.assertEqual(result["proposalStatus"], "accepted-owner-review")
                self.assertEqual(result["ownerApproval"]["evidence"], name)
                self.assertEqual(result["inputs"][name], review.digest(evidence.read_bytes()))
                evidence.write_text("Changed test fixture only; still not an actual approval.\n")
                changed = review.audit(self.root)
                self.assertNotEqual(result["sourceSHA256"], changed["sourceSHA256"])
        finally:
            evidence.unlink()

    def test_accepted_state_requires_an_actual_review_record(self):
        with self.proposal(lambda value: value.update(status="accepted-owner-review")):
            with self.assertRaisesRegex(ValueError, "actual owner decision record"):
                review.audit(self.root)

    def test_uninventoried_export_file_is_refused(self):
        path = self.root / review.KIT / "unrelated.txt"
        path.write_text("Keep unrelated owner data out of generated ownership.\n")
        try:
            with self.assertRaisesRegex(ValueError, "tree differs from its inventory"):
                review.audit(self.root)
        finally:
            path.unlink()

    def test_linked_inputs_and_path_traversal_are_refused_without_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "owner.txt"
            target.write_bytes(b"preserve")
            (root / "linked").symlink_to(target)
            for name in ("linked", "../owner.txt", "/owner.txt", "a//b", "a/./b", "a\\b"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    review.read(root, name)
            self.assertEqual(target.read_bytes(), b"preserve")

    def test_archive_traversal_duplicate_and_oversized_members_are_refused(self):
        for names, expected in [(["kit/../x"], {}), (["kit/x", "kit/x"], {"x": b"payload"}),
                                (["other/x"], {"x": b"payload"})]:
            buffer = io.BytesIO()
            with warnings.catch_warnings(), zipfile.ZipFile(buffer, "w") as archive:
                warnings.simplefilter("ignore", UserWarning)
                for name in names:
                    archive.writestr(name, b"payload")
            with self.subTest(names=names), self.assertRaises(ValueError):
                review.members(buffer.getvalue(), "kit", expected)
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("kit/x", b"x" * 1024)
        with patch.object(review, "MAX_FILE_BYTES", 128), self.assertRaisesRegex(ValueError, "unsafe"):
            review.members(buffer.getvalue(), "kit", {"x": b"x" * 1024})

    def test_duplicate_json_keys_are_not_silently_accepted(self):
        with self.assertRaisesRegex(ValueError, "Duplicate branding JSON key"):
            review.document(b'{"status":"proposed","status":"approved"}')


if __name__ == "__main__":
    unittest.main()
