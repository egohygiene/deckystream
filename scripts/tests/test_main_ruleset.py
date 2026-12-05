"""Owner-run ruleset safeguards; GitHub reads/writes are fixtures, never live."""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("protect_main", ROOT / "scripts/protect-main.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class GitHub:
    def __init__(self):
        self.calls = []
        self.repository = {"id": M.REPOSITORY_ID, "full_name": M.REPOSITORY,
                           "default_branch": "main", "archived": False,
                           "permissions": {"admin": True}}
        self.apps = {"chatgpt-codex-connector": 1144995, "dependabot": 29110,
                     "another-installed-app": 123, "github-actions": 15368}
        self.rulesets = [{"id": 42, "name": "unrelated stronger rule", "source_type": "Repository",
                          "source": M.REPOSITORY}]
        self.detail = None
        self.tag_detail = None
        self.saved = None
        self.created = {}

    def request(self, method, path, body=None):
        self.calls.append((method, path, copy.deepcopy(body)))
        if path == "/repos/" + M.REPOSITORY:
            return copy.deepcopy(self.repository)
        if path.startswith("/user/installations"):
            raise AssertionError("Ordinary gh logins cannot use App-user installation APIs")
        if path.startswith("/apps/"):
            slug = path.rsplit("/", 1)[-1]
            return {"slug": slug, "id": self.apps[slug]}
        if path.startswith("/repos/" + M.REPOSITORY + "/rulesets?"):
            return copy.deepcopy(self.rulesets)
        if path.endswith("/rulesets/7"):
            return copy.deepcopy(self.detail or self.created.get(7))
        if path.endswith("/rulesets/8"):
            return copy.deepcopy(self.tag_detail or self.created.get(8))
        if method == "POST" and path.endswith("/rulesets"):
            self.saved = copy.deepcopy(body)
            identity = 7
            used = {rule["id"] for rule in self.rulesets} | set(self.created)
            while identity in used:
                identity += 1
            self.created[identity] = {**copy.deepcopy(body), "id": identity}
            return copy.deepcopy(self.created[identity])
        raise AssertionError((method, path))

    def own_rule(self, changed=False, tags=False):
        identity, name = (8, M.TAG_NAME) if tags else (7, M.NAME)
        self.rulesets.append({"id": identity, "name": name, "source_type": "Repository", "source": M.REPOSITORY})
        policy = M.desired_release_tags if tags else M.desired
        detail = {**policy([
            {"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"},
            {"actor_id": 1144995, "actor_type": "Integration", "bypass_mode": "always"},
            {"actor_id": 29110, "actor_type": "Integration", "bypass_mode": "always"}]), "id": identity}
        if changed:
            detail["rules"].append({"type": "required_signatures"})
        if tags:
            self.tag_detail = detail
        else:
            self.detail = detail


class MainRuleset(unittest.TestCase):
    def run_script(self, api, arguments):
        output = io.StringIO()
        with patch.object(M, "api", side_effect=api.request), contextlib.redirect_stdout(output):
            M.main(arguments)
        return output.getvalue()

    def assert_read_only(self, api):
        self.assertTrue(api.calls)
        self.assertTrue(all(method == "GET" for method, _, _ in api.calls))

    def test_default_preview_is_read_only_and_targets_main_with_explicit_bypass(self):
        api = GitHub()
        output = self.run_script(api, [])
        self.assert_read_only(api)
        self.assertIn('"include": [\n        "refs/heads/main"', output)
        self.assertIn('"required_approving_review_count": 0', output)
        self.assertIn("Read-only preview", output)
        self.assertNotIn(M.TAG_NAME, output)
        self.assertIsNone(api.saved)

    def test_apply_creates_exactly_one_own_rule_then_reads_it_back(self):
        api = GitHub()
        unrelated = copy.deepcopy(api.rulesets)
        output = self.run_script(api, ["--apply"])
        mutations = [c for c in api.calls if c[0] != "GET"]
        self.assertEqual(len(mutations), 1)
        self.assertEqual(mutations[0][:2], ("POST", "/repos/" + M.REPOSITORY + "/rulesets"))
        self.assertEqual(api.calls[-1][:2], ("GET", "/repos/" + M.REPOSITORY + "/rulesets/7"))
        self.assertEqual(api.rulesets, unrelated)
        self.assertEqual({r["type"] for r in api.saved["rules"]}, {"deletion", "non_fast_forward", "pull_request"})
        self.assertEqual({a["actor_id"] for a in api.saved["bypass_actors"]}, {5, 1144995, 29110})
        self.assertIn("Verified main protection", output)

    def test_identical_existing_rule_is_noop_even_with_apply(self):
        api = GitHub()
        api.own_rule()
        output = self.run_script(api, ["--apply"])
        self.assert_read_only(api)
        self.assertIn("already exists; nothing changed", output)

    def test_existing_stronger_rule_is_preserved_and_refused(self):
        api = GitHub()
        api.own_rule(changed=True)
        original = copy.deepcopy(api.detail)
        with self.assertRaisesRegex(SystemExit, "will not weaken or replace"):
            self.run_script(api, ["--apply"])
        self.assert_read_only(api)
        self.assertEqual(api.detail, original)

    def test_inherited_matching_rule_is_never_replaced(self):
        api = GitHub()
        api.own_rule()
        api.rulesets[-1]["source_type"] = "Organization"
        with self.assertRaisesRegex(SystemExit, "inherited"):
            self.run_script(api, ["--apply"])
        self.assert_read_only(api)

    def test_wrong_repository_or_nonadmin_cannot_write(self):
        for changed in ({"id": 1}, {"default_branch": "master"}, {"permissions": {"admin": False}}):
            with self.subTest(changed=changed):
                api = GitHub()
                api.repository.update(changed)
                with self.assertRaisesRegex(SystemExit, "repository/main/admin check failed"):
                    self.run_script(api, ["--apply"])
                self.assert_read_only(api)

    def test_additional_app_is_explicit_and_repeated_slug_deduplicated(self):
        api = GitHub()
        self.run_script(api, ["--apply", "--app", "another-installed-app", "--app", "another-installed-app"])
        self.assertEqual([a["actor_id"] for a in api.saved["bypass_actors"]].count(123), 1)
        self.assertNotIn(15368, {a["actor_id"] for a in api.saved["bypass_actors"]})

    def test_oauth_admin_preview_and_apply_never_require_app_user_authentication(self):
        for arguments in (["--include-release-tags"], ["--include-release-tags", "--apply"]):
            with self.subTest(arguments=arguments):
                api = GitHub()
                requested = []

                def gh(command, input=None, **kwargs):
                    method, path = command[5:7]
                    requested.append(path)
                    if path.startswith("/user/installations"):
                        return subprocess.CompletedProcess(command, 1, b"", b"gh: You must authenticate with an access token authorized to a GitHub App in order to list installations (HTTP 403)")
                    value = api.request(method, path, json.loads(input) if input is not None else None)
                    return subprocess.CompletedProcess(command, 0, json.dumps(value).encode(), b"")

                with patch.object(M.subprocess, "run", side_effect=gh), contextlib.redirect_stdout(io.StringIO()) as output:
                    M.main(arguments)
                self.assertFalse(any(path.startswith("/user/") or path.startswith("/orgs/") for path in requested))
                self.assertIn("does not verify app installation selection", output.getvalue())
                if "--apply" in arguments:
                    self.assertIn("Verified release-tag protection", output.getvalue())
                else:
                    self.assert_read_only(api)

    def test_server_rejected_actor_stops_after_one_post_without_dropping_any_actor(self):
        api = GitHub()
        posts = []

        def gh(command, input=None, **kwargs):
            method, path = command[5:7]
            body = json.loads(input) if input is not None else None
            if method == "POST":
                posts.append((method, path, body))
                return subprocess.CompletedProcess(command, 1, b"", b"gh: Integration must be part of the ruleset source or owner organization; private-details (HTTP 422)")
            return subprocess.CompletedProcess(command, 0, json.dumps(api.request(method, path, body)).encode(), b"")

        with patch.object(M.subprocess, "run", side_effect=gh), contextlib.redirect_stdout(io.StringIO()) as output:
            with self.assertRaisesRegex(SystemExit, "POST repository rulesets.*HTTP 422") as error:
                M.main(["--include-release-tags", "--apply", "--app", "github-actions"])
        self.assertEqual(len(posts), 1)
        self.assertEqual({a["actor_id"] for a in posts[0][2]["bypass_actors"]}, {5, 1144995, 29110, 15368})
        self.assertNotIn("Verified", output.getvalue())
        self.assertNotIn("private-details", str(error.exception))

    def test_release_tag_preview_preserves_creation_for_future_publisher(self):
        api = GitHub()
        output = self.run_script(api, ["--include-release-tags"])
        self.assert_read_only(api)
        self.assertIn('"refs/tags/v*"', output)
        self.assertIn(M.TAG_NAME, output)
        policy = M.desired_release_tags([])
        self.assertEqual(policy["target"], "tag")
        self.assertEqual({rule["type"] for rule in policy["rules"]}, {"deletion", "non_fast_forward", "update"})
        self.assertNotIn("creation", {rule["type"] for rule in policy["rules"]})

    def test_apply_both_policies_preflights_all_then_verifies_each_creation(self):
        api = GitHub()
        output = self.run_script(api, ["--include-release-tags", "--apply"])
        writes = [c for c in api.calls if c[0] != "GET"]
        self.assertEqual([c[2]["name"] for c in writes], [M.NAME, M.TAG_NAME])
        self.assertTrue(all(c[0] == "POST" for c in writes))
        self.assertEqual(api.calls[-1][:2], ("GET", "/repos/" + M.REPOSITORY + "/rulesets/8"))
        self.assertEqual(api.created[7]["bypass_actors"], api.created[8]["bypass_actors"])
        self.assertIn("Verified release-tag protection", output)

    def test_identical_main_and_tags_are_noop_and_order_does_not_matter(self):
        api = GitHub()
        api.own_rule()
        api.own_rule(tags=True)
        api.detail["rules"].reverse()
        api.tag_detail["bypass_actors"].reverse()
        output = self.run_script(api, ["--include-release-tags", "--apply"])
        self.assert_read_only(api)
        self.assertEqual(output.count("already exists; nothing changed"), 2)

    def test_existing_main_does_not_prevent_adding_missing_tag_policy(self):
        api = GitHub()
        api.own_rule()
        self.run_script(api, ["--include-release-tags", "--apply"])
        writes = [c for c in api.calls if c[0] != "GET"]
        self.assertEqual(len(writes), 1)
        self.assertEqual(writes[0][2]["name"], M.TAG_NAME)

    def test_conflicting_tag_policy_refuses_before_creating_missing_main(self):
        api = GitHub()
        api.own_rule(changed=True, tags=True)
        original = copy.deepcopy(api.tag_detail)
        with self.assertRaisesRegex(SystemExit, "will not weaken or replace"):
            self.run_script(api, ["--include-release-tags", "--apply"])
        self.assert_read_only(api)
        self.assertEqual(api.tag_detail, original)

    def test_duplicate_named_or_inherited_tag_policy_is_refused(self):
        for inherited in (False, True):
            with self.subTest(inherited=inherited):
                api = GitHub()
                api.own_rule(tags=True)
                if inherited:
                    api.rulesets[-1]["source_type"] = "Organization"
                else:
                    api.rulesets.append(copy.deepcopy(api.rulesets[-1]))
                with self.assertRaises(SystemExit):
                    self.run_script(api, ["--include-release-tags", "--apply"])
                self.assert_read_only(api)

    def test_duplicate_list_members_cannot_hide_a_missing_rule_or_actor(self):
        for field in ("rules", "bypass_actors"):
            with self.subTest(field=field):
                api = GitHub()
                api.own_rule()
                api.detail[field][1] = copy.deepcopy(api.detail[field][0])
                with self.assertRaisesRegex(SystemExit, "will not weaken or replace"):
                    self.run_script(api, ["--apply"])
                self.assert_read_only(api)

    def test_changed_default_app_identity_cannot_gain_bypass(self):
        api = GitHub()
        api.apps["dependabot"] = 999
        with self.assertRaisesRegex(SystemExit, "App identity could not be verified"):
            self.run_script(api, ["--apply"])
        self.assert_read_only(api)

    def test_invalid_explicit_app_slug_is_refused(self):
        for slug in ("", "Any-Bot", "../apps/dependabot", "all*"):
            with self.subTest(slug=slug):
                api = GitHub()
                with self.assertRaisesRegex(SystemExit, "exact lowercase GitHub App slug"):
                    self.run_script(api, ["--apply", "--app", slug])
                self.assert_read_only(api)

    def test_malformed_repository_or_app_response_refuses_without_writes(self):
        api = GitHub()
        api.repository["permissions"] = None
        with self.assertRaisesRegex(SystemExit, "repository/main/admin check failed"):
            self.run_script(api, ["--apply"])
        self.assert_read_only(api)
        api = GitHub()
        api.apps["chatgpt-codex-connector"] = True
        with self.assertRaisesRegex(SystemExit, "App identity could not be verified"):
            self.run_script(api, ["--apply"])
        self.assert_read_only(api)

    def test_creation_or_readback_missing_actor_never_claims_verified_or_creates_second(self):
        for phase in ("creation", "readback"):
            with self.subTest(phase=phase):
                api = GitHub()
                request = api.request

                def incomplete(method, path, body=None):
                    result = request(method, path, body)
                    if (phase == "creation" and method == "POST") or (phase == "readback" and path.endswith("/rulesets/7")):
                        result["bypass_actors"].pop()
                    return result

                with patch.object(M, "api", side_effect=incomplete), contextlib.redirect_stdout(io.StringIO()) as output:
                    with self.assertRaises(SystemExit):
                        M.main(["--include-release-tags", "--apply"])
                self.assertEqual([c[0] for c in api.calls if c[0] != "GET"], ["POST"])
                self.assertNotIn("Verified", output.getvalue())

    def test_readback_difference_stops_before_creating_second_rule(self):
        api = GitHub()
        request = api.request

        def changed_readback(method, path, body=None):
            result = request(method, path, body)
            if method == "GET" and path.endswith("/rulesets/7"):
                result["enforcement"] = "disabled"
            return result

        with patch.object(M, "api", side_effect=changed_readback), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "Saved rule needs inspection"):
                M.main(["--apply", "--include-release-tags"])
        self.assertEqual([c[0] for c in api.calls if c[0] != "GET"], ["POST"])

    def test_permission_refusal_does_not_retry_or_leak_diagnostic(self):
        private = b"HTTP 403 secret-token-value"
        result = subprocess.CompletedProcess([], 1, b"", private)
        with patch.object(M.subprocess, "run", return_value=result) as run:
            with self.assertRaisesRegex(SystemExit, "authentication or permission") as error:
                M.api("GET", "/repos/" + M.REPOSITORY)
        run.assert_called_once()
        self.assertNotIn("secret-token-value", str(error.exception))
        self.assertIn("GET repository metadata (HTTP 403)", str(error.exception))

    def test_existing_gh_auth_is_used_without_requesting_token_variables(self):
        result = subprocess.CompletedProcess([], 0, b'{"ok": true}', b"")
        with patch.object(M.subprocess, "run", return_value=result) as run:
            self.assertEqual(M.api("GET", "/repos/" + M.REPOSITORY), {"ok": True})
        command = run.call_args.args[0]
        self.assertEqual(command[:6], ["gh", "api", "--hostname", "github.com", "--method", "GET"])
        self.assertNotIn("env", run.call_args.kwargs)

    def test_absent_gh_or_timed_out_read_stops_safely(self):
        for exception, message in ((FileNotFoundError(), "CLI is unavailable"),
                                   (subprocess.TimeoutExpired("gh", 60), "read could not finish")):
            with self.subTest(exception=type(exception).__name__):
                with patch.object(M.subprocess, "run", side_effect=exception) as run:
                    with self.assertRaisesRegex(SystemExit, message):
                        M.api("GET", "/repos/" + M.REPOSITORY)
                run.assert_called_once()

    def test_uncertain_create_is_never_automatically_retried(self):
        for response in (subprocess.TimeoutExpired("gh", 60),
                         subprocess.CompletedProcess([], 1, b"", b"HTTP 403 private-details"),
                         subprocess.CompletedProcess([], 0, b"invalid-json private-details", b"")):
            with self.subTest(response=type(response).__name__):
                kwargs = {"side_effect": response} if isinstance(response, Exception) else {"return_value": response}
                with patch.object(M.subprocess, "run", **kwargs) as run:
                    with self.assertRaisesRegex(SystemExit, "Inspect repository rules") as error:
                        M.api("POST", "/repos/" + M.REPOSITORY + "/rulesets", {"name": M.NAME})
                run.assert_called_once()
                self.assertNotIn("private-details", str(error.exception))

    def test_invalid_list_response_is_a_safe_refusal(self):
        for response in ({}, [None], {"rulesets": {}}):
            with self.subTest(response=response):
                with patch.object(M, "api", return_value=response):
                    with self.assertRaisesRegex(SystemExit, "Unsupported GitHub list response"):
                        M.pages("/repos/" + M.REPOSITORY + "/rulesets")


if __name__ == "__main__":
    unittest.main()
