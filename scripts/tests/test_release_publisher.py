import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("release_publisher", ROOT / "scripts/release_publisher.py")
pub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)
REVISION = "a" * 40
VERSION = "1.0.0-rc.1"
CONTRACT = {"version": VERSION, "tag": "v" + VERSION, "channel": "preview"}
HISTORY = ("# Changelog\n\n## " + VERSION + " — unreleased proposal\n\n"
           "<!-- deckystream-release-version:" + VERSION + " -->\n\n"
           "### User-visible changes\n\n- Fixture improvement.\n\n"
           "### Compatibility and security\n\n- Fixture compatibility.\n\n"
           "### Internal work\n\n- Fixture tooling.\n\n## Older history\n\nKeep old history.\n")


class FixtureGitHub:
    def __init__(self):
        self.releases = []
        self.remote = {}
        self.tag = None
        self.main = REVISION
        self.mutations = []
        self.fail_upload_once = False
        self.runs = []
        self.jobs = {}
        self.checks = [{"id": 1, "name": "CodeQL", "status": "completed", "conclusion": "success",
                        "head_sha": REVISION, "app": {"slug": pub.SECURITY_APP_SLUG,
                        "id": pub.SECURITY_APP_ID, "owner": {"login": "github"}}}]

    def call(self, method, path, body=None, *, allow_missing=False):
        base = path.split("?", 1)[0]
        if method != "GET":
            self.mutations.append((method, path, copy.deepcopy(body)))
        if base == pub.API:
            return {"id": pub.REPOSITORY_ID, "full_name": pub.REPOSITORY, "default_branch": "main", "archived": False}
        if base.endswith("/branches/main"):
            return {"commit": {"sha": self.main}}
        if "/git/ref/tags/" in base:
            return {"object": {"type": "commit", "sha": self.tag}} if self.tag else None
        if base.endswith("/check-runs"):
            return {"check_runs": self.checks}
        if base.endswith("/actions/runs"):
            return {"workflow_runs": self.runs}
        if base.endswith("/jobs"):
            return {"jobs": self.jobs[int(base.split("/")[-2])]}
        if base == pub.API + "/releases":
            if method == "GET":
                return copy.deepcopy(self.releases)
            release = {**body, "id": 1, "html_url": "https://example.invalid/release"}
            self.releases.append(release)
            return copy.deepcopy(release)
        if base.endswith("/assets"):
            return [{"name": name, "id": index + 10, "size": len(data)}
                    for index, (name, data) in enumerate(sorted(self.remote.items()))]
        if method == "PATCH" and base == pub.API + "/releases/1":
            self.releases[0].update(body)
            self.tag = REVISION
            return copy.deepcopy(self.releases[0])
        raise AssertionError((method, path, body))

    def download(self, path, destination):
        identifier = int(path.rsplit("/", 1)[1])
        row = sorted(self.remote.items())[identifier - 10]
        Path(destination).write_bytes(row[1])

    def upload(self, tag, path):
        self.mutations.append(("UPLOAD", tag, Path(path).name))
        if self.fail_upload_once:
            self.fail_upload_once = False
            raise ValueError("Interrupted fixture upload")
        self.remote[Path(path).name] = Path(path).read_bytes()


def qualified():
    github = FixtureGitHub()
    for index, path in enumerate((*pub.WORKFLOWS, pub.CODEQL), 1):
        github.runs.append({"id": index, "path": path, "head_sha": REVISION,
            "head_repository": {"full_name": pub.REPOSITORY}, "event": "dynamic" if path == pub.CODEQL else "push",
            "run_attempt": 1, "updated_at": "2026-12-04T01:00:00Z",
            "status": "completed", "conclusion": "success", "html_url": "https://example.invalid/run/" + str(index)})
        names = (["build (ubuntu-24.04)", "build (macos-15)", "build (windows-2025)"] if path.endswith("/build.yml")
                 else ["Analyze (" + x + ")" for x in pub.LANGUAGES] if path == pub.CODEQL else ["fixture"])
        stages = list(pub.CRITICAL_STEPS.get(path, ()))
        if path.endswith("/build.yml"):
            stages.append("Run go test ./...")
        if path.endswith("/lint.yml"):
            stages += ["Formatting", "Run go vet ./...", "Run staticcheck ./..."]
        github.jobs[index] = [{"name": name, "conclusion": "success", "head_sha": REVISION,
                               "steps": [{"name": stage, "conclusion": "success"} for stage in stages]} for name in names]
    return github


class Qualification(unittest.TestCase):
    def test_plan_only_stages_review_bytes_and_a_null_approval_template(self):
        github = FixtureGitHub()
        runs = {".github/workflows/steam-deck.yml": {"id": 1}, ".github/workflows/goreleaser.yml": {"id": 2}}
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(pub, "source_identity", return_value=CONTRACT), \
                patch.object(pub.subprocess, "check_output", return_value=HISTORY.encode()), \
                patch.object(pub, "qualification", return_value=runs), \
                patch.object(pub, "artifact", return_value=Path(temp)), \
                patch.object(pub, "delivery_assets", return_value={"plugin.zip": b"fixture", "release-notes.md": b"notes"}), \
                patch.object(pub, "generic_assets", return_value={"generic.tar.gz": b"fixture archive"}):
            output = Path(temp) / "review"
            result = pub.plan(REVISION, output, github)
            template = pub.document((output / "approval-template.json").read_bytes())
            self.assertEqual(result["publication"], "not performed")
            self.assertIsNone(template["decision"])
            self.assertIsNone(template["rights"])
            self.assertIsNone(template["device_acceptance"])
            self.assertEqual(template["plan_sha256"], pub.sha((output / "plan.json").read_bytes()))
            with self.assertRaisesRegex(ValueError, "Actual owner approval"):
                pub.approved(result, template["plan_sha256"], template)
        self.assertEqual(github.mutations, [])

    def test_release_body_uses_exact_version_categories_without_unreleased_markers(self):
        notes = pub.changelog_notes(HISTORY, CONTRACT, REVISION)
        self.assertIn("Release candidate for testing", notes)
        self.assertIn("### User-visible changes", notes)
        self.assertIn("Fixture tooling", notes)
        self.assertNotIn("unreleased proposal", notes)
        self.assertNotIn("<!--", notes)
        self.assertNotIn("Keep old history", notes)
        with self.assertRaisesRegex(ValueError, "changelog proposal"):
            pub.changelog_notes("# Changelog\n\n## Older version\n", CONTRACT, REVISION)

    def test_actual_workflow_identity_and_all_platforms_and_languages_are_required(self):
        github = qualified()
        result = pub.qualification(github, REVISION)
        self.assertEqual(set(result), {*pub.WORKFLOWS, pub.CODEQL})
        self.assertEqual(github.mutations, [])
        github.runs[0]["path"] = ".github/workflows/spoof.yml"
        with self.assertRaisesRegex(ValueError, "Missing exact-source"):
            pub.qualification(github, REVISION)

    def test_failed_missing_wrong_source_or_zero_step_qualification_refuses(self):
        for change in [lambda g: g.runs[0].update(conclusion="failure"),
                       lambda g: g.runs[0].update(head_sha="b" * 40),
                       lambda g: g.jobs[1][0].update(steps=[]),
                       lambda g: g.jobs[1].pop(),
                       lambda g: g.jobs[7].pop()]:
            github = qualified()
            change(github)
            with self.assertRaises(ValueError):
                pub.qualification(github, REVISION)
            self.assertEqual(github.mutations, [])

    def test_latest_failed_attempt_and_security_result_cannot_reuse_older_pass(self):
        github = qualified()
        github.runs.append({**github.runs[0], "id": 100, "conclusion": "failure"})
        with self.assertRaisesRegex(ValueError, "Latest qualification"):
            pub.qualification(github, REVISION)
        github = qualified()
        github.checks.append({**github.checks[0], "id": 2, "conclusion": "neutral"})
        with self.assertRaisesRegex(ValueError, "CodeQL security"):
            pub.qualification(github, REVISION)

    def test_older_run_id_with_newer_rerun_state_cannot_hide_behind_a_successful_newer_id(self):
        for status, conclusion in [("queued", None), ("in_progress", None), ("completed", "failure")]:
            for updated in ("2026-12-04T01:00:01Z", "2026-12-04T01:00:00Z"):
                github = qualified()
                original = github.runs[0]
                newer_id = {**original, "id": 101, "html_url": "https://example.invalid/run/101"}
                github.runs.append(newer_id)
                github.jobs[101] = copy.deepcopy(github.jobs[1])
                original.update(run_attempt=2, updated_at=updated, status=status, conclusion=conclusion)
                with self.assertRaisesRegex(ValueError, "Latest qualification"):
                    pub.qualification(github, REVISION)
                self.assertEqual(github.mutations, [])

    def test_missing_invalid_or_naive_execution_timestamp_never_falls_back_to_run_id(self):
        for updated in (None, "not-a-time", "2026-12-04T01:00:00"):
            github = qualified()
            github.runs[0]["updated_at"] = updated
            with self.assertRaisesRegex(ValueError, "timestamp"):
                pub.qualification(github, REVISION)
            self.assertEqual(github.mutations, [])

    def test_only_expected_push_dependency_review_skip_is_allowed(self):
        github = qualified()
        github.jobs[3].append({"name": "dependency-review", "conclusion": "skipped"})
        pub.qualification(github, REVISION)
        github.jobs[3][-1]["name"] = "candidate"
        with self.assertRaisesRegex(ValueError, "Unexpected skipped"):
            pub.qualification(github, REVISION)

    def test_skipped_native_browser_audit_or_static_step_cannot_reuse_job_success(self):
        for index in (3, 4, 5, 6, 7):
            github = qualified()
            github.jobs[index][0]["steps"][-1]["conclusion"] = "skipped"
            with self.assertRaises(ValueError):
                pub.qualification(github, REVISION)
            self.assertEqual(github.mutations, [])

    def test_archive_traversal_links_duplicates_and_expansion_are_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            for names in [["../escape"], ["/absolute"], ["good", "good"]]:
                stream = io.BytesIO()
                with warnings.catch_warnings(), zipfile.ZipFile(stream, "w") as archive:
                    warnings.simplefilter("ignore", UserWarning)
                    for name in names:
                        archive.writestr(name, b"fixture")
                with self.assertRaises(ValueError):
                    pub.unpack(stream.getvalue(), Path(temp))
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as archive:
                link = zipfile.ZipInfo("linked")
                link.create_system = 3
                link.external_attr = 0o120777 << 16
                archive.writestr(link, b"../escape")
            with self.assertRaisesRegex(ValueError, "Linked/encrypted"):
                pub.unpack(stream.getvalue(), Path(temp))
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as archive:
                archive.writestr("bounded", b"123")
            with patch.object(pub, "LIMIT", 1):
                with self.assertRaisesRegex(ValueError, "expansion"):
                    pub.unpack(stream.getvalue(), Path(temp))
            self.assertFalse((Path(temp).parent / "escape").exists())


class Publication(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.plan = self.root / "plan"
        self.plan.mkdir()
        (self.plan / "assets").mkdir()
        self.files = {"release-notes.md": b"Actual reviewed fixture notes\n", "plugin.zip": b"fixture package"}
        for name, data in self.files.items():
            (self.plan / "assets" / name).write_bytes(data)
        self.value = {"schema": "deckystream.publication-plan/v1", "repository": pub.REPOSITORY,
            "revision": REVISION, **CONTRACT, "qualification": {"fixture": "exact qualified source"},
            "release_notes": pub.changelog_notes(HISTORY, CONTRACT, REVISION),
            "assets": {name: {"sha256": pub.sha(data), "size": len(data)} for name, data in self.files.items()}}
        self.write_plan()
        self.approval = {"schema": "deckystream.publication-approval/v1", "repository": pub.REPOSITORY,
            "revision": REVISION, "version": VERSION, "plan_sha256": self.digest,
            "decision": "approve-publication", "approved_by": "TEST FIXTURE ONLY",
            "approved_at": "2026-12-04T00:00:00Z", "evidence": "test fixture; no actual owner approval",
            "rights": "confirmed-for-this-plan", "publisher": "test fixture only", "contact": "test fixture only",
            "signing": "unsigned-approved", "device_acceptance": None}
        self.approval_path = self.root / "approval.json"
        self.write_approval()
        self.github = FixtureGitHub()
        self.source = patch.object(pub, "source_identity", return_value=CONTRACT)
        self.checks = patch.object(pub, "qualification", return_value=self.value["qualification"])
        self.original_revalidate = pub.revalidate_plan
        self.payload = patch.object(pub, "revalidate_plan")
        self.source.start()
        self.checks.start()
        self.payload.start()

    def tearDown(self):
        self.payload.stop()
        self.checks.stop()
        self.source.stop()
        self.temp.cleanup()

    def write_plan(self):
        raw = pub.encoded(self.value)
        self.digest = pub.sha(raw)
        (self.plan / "plan.json").write_bytes(raw)
        (self.plan / "plan.sha256").write_text(self.digest + "\n")

    def write_approval(self):
        self.approval_path.write_bytes(pub.encoded(self.approval))

    def run_publish(self, confirmation=None):
        return pub.publish(self.plan, self.approval_path,
            confirmation or "publish v" + VERSION + " " + REVISION, self.github)

    def test_rc_stages_draft_checks_actual_remote_bytes_then_publishes_without_latest(self):
        result = self.run_publish()
        self.assertEqual(result["outcome"], "published")
        self.assertEqual(self.github.remote, self.files)
        create = next(row[2] for row in self.github.mutations if row[0] == "POST")
        final = next(row[2] for row in self.github.mutations if row[0] == "PATCH")
        self.assertTrue(create["draft"])
        self.assertTrue(final["prerelease"])
        self.assertEqual(final["make_latest"], "false")

    def test_actual_approval_exact_phrase_and_complete_plan_bytes_are_required_before_writes(self):
        for mutate in [lambda: self.approval.update(decision=None),
                       lambda: self.approval.update(plan_sha256="b" * 64),
                       lambda: self.approval.update(rights=None),
                       lambda: self.approval.update(publisher=None)]:
            saved = copy.deepcopy(self.approval)
            mutate()
            self.write_approval()
            with self.assertRaises(ValueError):
                self.run_publish()
            self.assertEqual(self.github.mutations, [])
            self.approval = saved
        self.write_approval()
        with self.assertRaisesRegex(ValueError, "confirmation"):
            self.run_publish("publish something")
        (self.plan / "assets/plugin.zip").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            self.run_publish()
        self.assertEqual(self.github.mutations, [])

    def test_main_source_or_tag_conflict_never_moves_or_overwrites_existing_release(self):
        self.github.main = "b" * 40
        with self.assertRaisesRegex(ValueError, "Main moved"):
            self.run_publish()
        self.github.main = REVISION
        self.github.tag = "b" * 40
        with self.assertRaisesRegex(ValueError, "never move"):
            self.run_publish()
        self.assertEqual(self.github.mutations, [])

    def test_interrupted_matching_draft_resumes_and_identical_completed_release_is_idempotent(self):
        self.github.fail_upload_once = True
        with self.assertRaisesRegex(ValueError, "Interrupted"):
            self.run_publish()
        self.assertTrue(self.github.releases[0]["draft"])
        self.assertEqual(self.run_publish()["outcome"], "published")
        before = copy.deepcopy(self.github.mutations)
        self.assertEqual(self.run_publish()["outcome"], "already-published-identical")
        self.assertEqual(self.github.mutations, before)

    def test_remote_same_name_and_size_with_wrong_bytes_is_not_clobbered(self):
        self.run_publish()
        self.github.releases[0]["draft"] = True
        self.github.remote["plugin.zip"] = b"X" * len(self.files["plugin.zip"])
        before = copy.deepcopy(self.github.mutations)
        with self.assertRaisesRegex(ValueError, "never clobber"):
            self.run_publish()
        self.assertEqual(self.github.mutations, before)
        self.github.remote["plugin.zip"] = self.files["plugin.zip"]
        self.github.releases[0]["body"] += "\nUnreviewed extra notes"
        with self.assertRaisesRegex(ValueError, "Existing release conflicts"):
            self.run_publish()
        self.assertEqual(self.github.mutations, before)

    def test_stable_needs_its_own_version_source_and_actual_device_acceptance(self):
        self.value.update(version="1.0.0", tag="v1.0.0", channel="stable")
        self.write_plan()
        self.approval.update(version="1.0.0", plan_sha256=self.digest)
        self.write_approval()
        with self.assertRaisesRegex(ValueError, "device acceptance"):
            pub.approved(self.value, self.digest, self.approval)
        self.approval["device_acceptance"] = {"decision": "accepted", "revision": REVISION,
            "version": "1.0.0", "evidence": "TEST FIXTURE ONLY, not actual device acceptance"}
        pub.approved(self.value, self.digest, self.approval)
        self.write_approval()
        with self.assertRaisesRegex(ValueError, "version/tag/channel"):
            self.run_publish("publish v1.0.0 " + REVISION)
        self.assertEqual(self.github.mutations, [])

    def test_forged_preview_label_on_stable_source_cannot_bypass_device_gate(self):
        self.value.update(version="1.0.0", tag="v1.0.0", channel="preview")
        self.write_plan()
        self.approval.update(version="1.0.0", plan_sha256=self.digest)
        self.write_approval()
        with patch.object(pub, "source_identity", return_value={"version": "1.0.0", "tag": "v1.0.0", "channel": "stable"}):
            with self.assertRaisesRegex(ValueError, "version/tag/channel"):
                self.run_publish("publish v1.0.0 " + REVISION)
        self.assertEqual(self.github.mutations, [])

    def test_even_a_rehashed_plan_must_match_reconstructed_qualified_payload(self):
        with patch.object(pub, "plan", return_value={**self.value, "assets": {}}):
            with self.assertRaisesRegex(ValueError, "qualified source artifacts"):
                # Call the unmocked implementation while other publication tests
                # deliberately isolate API mutation sequencing from source audits.
                self.original_revalidate(self.value, self.digest, self.github)
        self.assertEqual(self.github.mutations, [])


if __name__ == "__main__":
    unittest.main()
