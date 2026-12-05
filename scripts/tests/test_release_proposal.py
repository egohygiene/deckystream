"""Real private Git objects/leases; all GitHub operations are an in-memory fake."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("release_proposal", Path(__file__).parents[1] / "release_proposal.py")
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)


class FakeGitHub:
    def __init__(self, root, revision):
        self.root, self.revision = root, revision
        self.releases, self.pull, self.calls = [], None, []
        self.fail_create = False

    def call(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "GET" and path == "/repos/" + P.REPOSITORY:
            return {"id": P.REPOSITORY_ID, "full_name": P.REPOSITORY, "default_branch": "main", "archived": False}
        if path.endswith("/branches/main"):
            return {"commit": {"sha": self.revision}}
        if method == "GET" and "/releases?" in path:
            return self.releases
        if method == "GET" and "/pulls?" in path:
            return [self.pull] if self.pull else []
        if method == "GET" and "/git/commits/" in path:
            head = path.rsplit("/", 1)[1]
            row = json.loads(P.git("show", "-s", "--format={\"tree\":\"%T\",\"parents\":\"%P\"}", head, root=self.root))
            return {"tree": {"sha": row["tree"]}, "parents": [{"sha": v} for v in row["parents"].split()],
                    "message": P.git("show", "-s", "--format=%B", head, root=self.root).decode()}
        if method == "POST" and path.endswith("/pulls"):
            if self.fail_create:
                self.fail_create = False
                raise ValueError("simulated interrupted PR reporting")
            branch = body["head"]
            head = P.git("ls-remote", "--heads", "origin", "refs/heads/" + branch, root=self.root).decode().split()[0]
            self.pull = {"number": 99, "html_url": "https://github.com/egohygiene/deckystream/pull/99", "body": body["body"],
                         "head": {"sha": head, "ref": branch, "repo": {"full_name": P.REPOSITORY}}, "base": {"ref": "main"}, "draft": body["draft"]}
            return self.pull
        if method == "PATCH" and "/pulls/" in path:
            head = P.git("ls-remote", "--heads", "origin", "refs/heads/" + self.pull["head"]["ref"], root=self.root).decode().split()[0]
            self.pull["head"]["sha"] = head
            self.pull["body"] = body["body"]
            return self.pull
        if method == "POST" and path.endswith("/dispatches"):
            return None
        raise AssertionError((method, path, body))


class ReleaseProposalTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="deckystream-proposal-test-")
        self.addCleanup(self.temporary.cleanup)
        base = Path(self.temporary.name)
        self.root, self.remote = base / "source", base / "remote.git"
        # Only the destination guard is bypassed for this private local Git
        # transport. The guard itself is exercised separately below.
        self.remote_guard = patch.object(P, "require_push_remote")
        self.remote_guard.start()
        self.addCleanup(self.remote_guard.stop)
        self.root.mkdir()
        subprocess.run(["git", "init", "--bare", str(self.remote)], check=True, capture_output=True)
        self.git("init", "-b", "main")
        self.git("config", "user.name", "fixture-only")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("remote", "add", "origin", str(self.remote))
        self.put("VERSION", "1.0.0-rc.1\n")
        self.put("CHANGELOG.md", "# Changelog\n\nOld source history remains unchanged.\n\n## Historical\n\nOriginal old receipt.\n")
        self.put("steamdeck/decky/package.json", json.dumps({"name": "deckystream-decky", "version": "1.0.0-rc.1"}, indent=2) + "\n")
        self.put("steamdeck/decky/package-lock.json", json.dumps({"name": "deckystream-decky", "version": "1.0.0-rc.1", "packages": {"": {"version": "1.0.0-rc.1"}}}, indent=2) + "\n")
        self.git("add", ".")
        self.git("commit", "-m", "feat: first preview")
        self.git("push", "origin", "main")
        self.revision = self.git("rev-parse", "HEAD").decode().strip()
        self.github = FakeGitHub(self.root, self.revision)

    def git(self, *args):
        return P.git(*args, root=self.root)

    def put(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)

    def plan(self, requested=None):
        return P.prepare(self.root, requested=requested, github=self.github)

    def test_nonpublishing_plan_keeps_checkout_and_refs_unchanged(self):
        before = self.git("show-ref")
        result = self.plan()
        self.assertEqual(result["version"], "1.0.0-rc.1")
        self.assertEqual(result["publication"], "not performed")
        self.assertEqual(before, self.git("show-ref"))
        self.assertFalse(self.git("status", "--porcelain"))
        self.assertTrue(all(method == "GET" for method, _, _ in self.github.calls))

    def test_real_branch_proposal_leaves_worktree_and_main_alone(self):
        result = P.apply(self.plan("1.0.0-rc.2"), self.root, self.github)
        self.assertEqual(result["outcome"], "draft-proposed")
        self.assertTrue(self.github.pull["draft"])
        self.assertEqual(self.git("rev-parse", "HEAD").decode().strip(), self.revision)
        self.assertFalse(self.git("status", "--porcelain"))
        self.assertEqual(self.git("show", result["proposal_sha"] + ":VERSION"), b"1.0.0-rc.2\n")
        dispatches = [path for method, path, _ in self.github.calls if method == "POST" and path.endswith("dispatches")]
        self.assertEqual(len(dispatches), 6)
        self.assertFalse(any(method != "GET" and ("/releases" in path or "/tags" in path) for method, path, _ in self.github.calls))

    def test_repeated_identical_proposal_reuses_generated_head_and_manual_notes(self):
        plan = self.plan()
        first = P.apply(plan, self.root, self.github)
        self.github.pull["body"] += "\n\nOwner review note preserved."
        with patch.object(P, "git", wraps=P.git) as calls:
            second = P.apply(plan, self.root, self.github)
        self.assertEqual(first["proposal_sha"], second["proposal_sha"])
        self.assertFalse(any(call.args and call.args[0] in {"push", "commit-tree"} for call in calls.call_args_list))
        self.assertTrue(self.github.pull["body"].endswith("Owner review note preserved."))

    def test_interrupted_pr_creation_preserves_and_resumes_identical_branch(self):
        plan = self.plan()
        self.github.fail_create = True
        with self.assertRaisesRegex(ValueError, "interrupted PR"):
            P.apply(plan, self.root, self.github)
        preserved = self.git("ls-remote", "--heads", "origin", "refs/heads/" + plan["branch"]).decode().split()[0]
        with patch.object(P, "git", wraps=P.git) as calls:
            result = P.apply(plan, self.root, self.github)
        self.assertEqual(result["proposal_sha"], preserved)
        self.assertFalse(any(call.args and call.args[0] == "push" for call in calls.call_args_list))

    def test_manual_head_changes_are_never_force_overwritten(self):
        plan = self.plan()
        P.apply(plan, self.root, self.github)
        # The remote branch is deliberately changed to an ordinary owner commit.
        self.put("owner.txt", "Keep this source change.\n")
        self.git("add", "owner.txt")
        self.git("commit", "-m", "owner: private review work")
        owner = self.git("rev-parse", "HEAD").decode().strip()
        self.git("push", "--force", "origin", owner + ":refs/heads/" + plan["branch"])
        self.github.pull["head"]["sha"] = owner
        with self.assertRaisesRegex(ValueError, "changed outside automation"):
            P.apply(plan, self.root, self.github)
        self.assertEqual(self.git("ls-remote", "--heads", "origin", "refs/heads/" + plan["branch"]).decode().split()[0], owner)

    def test_changelog_keeps_history_and_classifies_reviewable_public_notes(self):
        old = (self.root / "CHANGELOG.md").read_text()
        commits = [{"sha": "a" * 40, "subject": "fix: microphone status"},
                   {"sha": "b" * 40, "subject": "build(deps): patched codec"},
                   {"sha": "c" * 40, "subject": "docs: explain setup"},
                   {"sha": "d" * 40, "subject": "feat(api)!: remove old field"}]
        result = P.changelog(old, "1.0.0-rc.1", commits)
        self.assertIn(old.split("# Changelog\n", 1)[1].lstrip("\n"), result)
        self.assertLess(result.index("microphone status"), result.index("### Compatibility"))
        self.assertIn("patched codec", result)
        self.assertLess(result.index("### Compatibility"), result.index("remove old field"))
        self.assertLess(result.index("remove old field"), result.index("### Internal"))
        self.assertIn("explain setup", result)
        self.assertEqual(P.changelog(result, "1.0.0-rc.1", commits), result)

    def test_own_release_commits_do_not_create_an_endless_changelog_loop(self):
        row = {"sha": "a" * 40, "subject": "Merge pull request #100", "message": "Merge pull request\n\nchore(release): prepare v1.0.0-rc.1"}
        self.assertFalse(any(P.classify([row]).values()))

    def test_published_rc_advances_rc_and_stable_never_auto_promotes_rc(self):
        self.assertEqual(P.next_version("1.0.0-rc.1", False), "1.0.0-rc.1")
        self.assertEqual(P.next_version("1.0.0-rc.1", True), "1.0.0-rc.2")
        self.assertEqual(P.next_version("1.0.0", True), "1.0.1")
        self.git("tag", "v1.0.0-rc.1")
        self.put("subsequent.txt", "A public source fix.\n")
        self.git("add", "subsequent.txt")
        self.git("commit", "-m", "fix: subsequent source change")
        self.github.revision = self.git("rev-parse", "HEAD").decode().strip()
        self.github.releases = [{"draft": False, "tag_name": "v1.0.0-rc.1", "prerelease": True}]
        self.assertEqual(self.plan()["version"], "1.0.0-rc.2")

    def test_version_cannot_move_backward_or_reuse_published_version(self):
        with self.assertRaisesRegex(ValueError, "backward"):
            self.plan("0.9.0")
        self.github.releases = [{"draft": False, "tag_name": "v1.0.0-rc.1", "prerelease": True}]
        with self.assertRaisesRegex(ValueError, "follow every published"):
            self.plan("1.0.0-rc.1")
        self.github.releases[0]["prerelease"] = False
        with self.assertRaisesRegex(ValueError, "flag disagree"):
            self.plan("1.0.0-rc.2")

    def test_main_change_or_dirty_source_refuses_without_writes(self):
        self.github.revision = "f" * 40
        with self.assertRaisesRegex(ValueError, "current clean main"):
            self.plan()
        self.github.revision = self.revision
        self.put("unrelated.txt", "Keep me")
        with self.assertRaisesRegex(ValueError, "current clean main"):
            self.plan()
        self.assertTrue(all(method == "GET" for method, _, _ in self.github.calls))

    def test_unknown_files_cannot_enter_generated_release_proposal(self):
        plan = self.plan()
        plan["files"][".github/workflows/unreviewed.yml"] = b"keep out"
        with self.assertRaisesRegex(ValueError, "file inventory"):
            P.apply(plan, self.root, self.github)

    def test_explicit_qualification_requests_real_workflows_without_a_release(self):
        result = P.request_checks(self.revision, self.root, self.github)
        self.assertEqual(result["outcome"], "qualification-requested-not-passed")
        mutations = [(path, value) for method, path, value in self.github.calls if method != "GET"]
        self.assertEqual(len(mutations), 6)
        self.assertTrue(all(path.endswith("/dispatches") and value == {"ref": "main"} for path, value in mutations))

    def test_qualification_refuses_non_main_or_abbreviated_sources(self):
        with self.assertRaisesRegex(ValueError, "full lowercase"):
            P.request_checks(self.revision[:7], self.root, self.github)
        self.github.revision = "f" * 40
        with self.assertRaisesRegex(ValueError, "Main moved"):
            P.request_checks(self.revision, self.root, self.github)
        self.assertFalse(any(method != "GET" for method, _, _ in self.github.calls))

    def test_push_destination_guard_refuses_other_or_multiple_repositories(self):
        self.remote_guard.stop()
        with self.assertRaisesRegex(ValueError, "exact deckystream GitHub"):
            P.require_push_remote(self.root)
        with patch.object(P, "git", return_value=b"https://github.com/egohygiene/deckystream.git\nhttps://github.com/another/project.git\n"):
            with self.assertRaisesRegex(ValueError, "one exact"):
                P.require_push_remote(self.root)
        with patch.object(P, "git", return_value=b"https://github.com/egohygiene/deckystream.git\n"):
            P.require_push_remote(self.root)


if __name__ == "__main__":
    unittest.main()
