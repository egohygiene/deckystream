#!/usr/bin/env python3
"""Preview/create main and optional release-tag protection with explicit bypass.

Default is a read-only main preview. --include-release-tags also protects v*
tags against deletion/movement without restricting new tag creation. --apply
creates only missing named rules; identical rules are no-ops and differing
existing rules are never replaced. --app selects one exact installed GitHub App
slug. Future bots are not automatically trusted. Bypass does not grant write
permissions, and workflow GITHUB_TOKENs do not inherit another app's bypass.
Public app identities are checked without App-user installation APIs. GitHub
validates bypass eligibility when saving; readback verifies the exact policy,
not the app's installation selection or repository write access.
"""
import argparse
import json
import re
import subprocess

REPOSITORY = "egohygiene/deckystream"
REPOSITORY_ID = 1467389697
NAME = "deckystream-main-owner-and-bots"
TAG_NAME = "deckystream-release-tags-owner-and-bots"
DEFAULT_APPS = ("chatgpt-codex-connector", "dependabot")
DEFAULT_APP_IDS = {"chatgpt-codex-connector": 1144995, "dependabot": 29110}


def error_context(method, path, diagnostic):
    """Expose a fixed endpoint category/status, never raw GitHub diagnostics."""
    if path.startswith("/apps/"):
        category = "GitHub App identity"
    elif path.startswith("/repos/" + REPOSITORY + "/rulesets"):
        category = "repository rulesets"
    elif path == "/repos/" + REPOSITORY:
        category = "repository metadata"
    else:
        category = "GitHub API"
    match = re.search(r"\bHTTP\s+([1-5][0-9]{2})\b", diagnostic)
    status = " (HTTP " + match[1] + ")" if match else ""
    return method + " " + category + status


def api(method, path, body=None):
    command = ["gh", "api", "--hostname", "github.com", "--method", method, path]
    if body is not None:
        command += ["--input", "-"]
    try:
        result = subprocess.run(command, input=json.dumps(body).encode() if body is not None else None,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except FileNotFoundError:
        raise SystemExit("GitHub CLI is unavailable. Install gh and use your ordinary administrator login; no token is needed in this script.") from None
    except (OSError, subprocess.TimeoutExpired):
        if method != "GET":
            raise SystemExit("GitHub creation outcome is unknown. Inspect repository rules before retrying; no automatic retry, replacement or deletion.") from None
        raise SystemExit("GitHub read could not finish. Inspect current rules before retrying an apply; no automatic retry.") from None
    if result.returncode:
        diagnostic = result.stderr.decode(errors="replace")
        context = error_context(method, path, diagnostic)
        if method != "GET":
            raise SystemExit("GitHub refused creation or its outcome is unknown for " + context + ". Inspect repository rules and administrator permissions before retrying; no automatic replacement or deletion.")
        if re.search(r"\b(?:401|403)\b|authentication|not logged", diagnostic, re.IGNORECASE):
            raise SystemExit("GitHub authentication or permission check failed for " + context + ". Use your ordinary administrator gh login with repository Administration read/write access; inspect current rules before retrying an apply.")
        raise SystemExit("GitHub refused a read for " + context + ". Check repository access with your ordinary gh login; inspect current rules before retrying an apply.")
    try:
        return json.loads(result.stdout)
    except (ValueError, UnicodeError):
        if method != "GET":
            raise SystemExit("GitHub creation response could not be verified. Inspect repository rules before retrying; no automatic replacement or deletion.") from None
        raise SystemExit("GitHub returned an unsupported read response. Inspect current rules before retrying an apply.") from None


def desired(actors):
    return {"name": NAME, "target": "branch", "enforcement": "active",
            "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
            "bypass_actors": actors,
            "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
                      {"type": "pull_request", "parameters": {
                          "required_approving_review_count": 0,
                          "dismiss_stale_reviews_on_push": False,
                          "require_code_owner_review": False,
                          "require_last_push_approval": False,
                          "required_review_thread_resolution": False}}]}


def desired_release_tags(actors):
    return {"name": TAG_NAME, "target": "tag", "enforcement": "active",
            "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
            "bypass_actors": actors,
            "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "update"}]}


def pages(path, key=None):
    result = []
    for page in range(1, 101):
        value = api("GET", path + "?per_page=100&page=" + str(page))
        rows = value.get(key) if key and isinstance(value, dict) else value if not key else None
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise SystemExit("Unsupported GitHub list response; no rule writes attempted.")
        result.extend(rows)
        if len(rows) < 100:
            return result
    raise SystemExit("Repository list exceeded the bounded scan; inspect in GitHub.")


def equivalent(actual, expected):
    """Ignore response metadata/defaulted fields, never ignore extra rules/actors."""
    def contains(a, e):
        if isinstance(e, dict):
            return isinstance(a, dict) and all(k in a and contains(a[k], v) for k, v in e.items())
        if isinstance(e, list):
            if not isinstance(a, list) or len(a) != len(e):
                return False
            remaining = list(a)
            for item in e:
                for index, actual in enumerate(remaining):
                    if contains(actual, item):
                        remaining.pop(index)
                        break
                else:
                    return False
            return True
        return a == e
    return contains(actual, expected)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="create missing selected rules; default is read-only preview")
    parser.add_argument("--include-release-tags", action="store_true", help="also protect existing v* release tags against deletion/movement; permit new tags")
    parser.add_argument("--app", action="append", default=[], help="additional installed GitHub App slug to allow; repeatable")
    args = parser.parse_args(argv)
    repository = api("GET", "/repos/" + REPOSITORY)
    if (not isinstance(repository, dict)
            or repository.get("id") != REPOSITORY_ID or repository.get("full_name") != REPOSITORY
            or repository.get("default_branch") != "main" or repository.get("archived") is not False
            or not isinstance(repository.get("permissions"), dict)
            or repository.get("permissions", {}).get("admin") is not True):
        raise SystemExit("Exact repository/main/admin check failed; no rules changed.")
    # This is the built-in repository administrator role. The connector's
    # existing credential acts as this user OR as its named installed app.
    actors = [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]
    apps = list(dict.fromkeys((*DEFAULT_APPS, *args.app)))
    for slug in apps:
        if not slug or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in slug):
            raise SystemExit("Use an exact lowercase GitHub App slug; no rules changed.")
        app = api("GET", "/apps/" + slug)
        if (not isinstance(app, dict) or app.get("slug") != slug
                or type(app.get("id")) is not int or app["id"] <= 0
                or (slug in DEFAULT_APP_IDS and app["id"] != DEFAULT_APP_IDS[slug])):
            raise SystemExit("App identity could not be verified; no rules changed.")
        # /user/installations requires GitHub App-user authentication, so it is
        # not a precondition for an ordinary administrator gh OAuth login.
        # GitHub validates eligible bypass actors on creation. Exact readback
        # proves only the accepted policy, never an app's actual repo access.
        actors.append({"actor_id": app["id"], "actor_type": "Integration", "bypass_mode": "always"})
    payloads = [("main", desired(actors))]
    if args.include_release_tags:
        payloads.append(("release-tag", desired_release_tags(actors)))
    current = pages("/repos/" + REPOSITORY + "/rulesets")
    missing = []
    # Inspect every selected name before any write: a conflicting tag policy
    # must not leave an otherwise avoidable partial main-only application.
    for label, payload in payloads:
        matching = [r for r in current if r.get("name") == payload["name"]]
        if len(matching) > 1:
            raise SystemExit("Multiple matching rules exist; inspect them in GitHub. No rules changed.")
        if matching:
            rule = matching[0]
            if rule.get("source_type") != "Repository" or rule.get("source") != REPOSITORY:
                raise SystemExit("A matching inherited rule exists; no rules changed.")
            if type(rule.get("id")) is not int or rule["id"] <= 0:
                raise SystemExit("Existing rule identity could not be verified; no rules changed.")
            detail = api("GET", "/repos/" + REPOSITORY + "/rulesets/" + str(rule["id"]))
            if isinstance(detail, dict) and detail.get("id") == rule["id"] and equivalent(detail, payload):
                print("The exact " + label + " protection rule already exists; nothing changed for this rule.")
                continue
            raise SystemExit("The named rule already has different settings. Inspect it in GitHub; this script will not weaken or replace it.")
        missing.append((label, payload))
    for _, payload in missing:
        print(json.dumps(payload, indent=2))
    print("App identities verified. GitHub checks bypass eligibility when saving; this does not verify app installation selection or grant repository write access.")
    if not args.apply:
        print("Read-only preview. Add --apply to create missing selected rules.")
        return
    for label, payload in missing:
        result = api("POST", "/repos/" + REPOSITORY + "/rulesets", payload)
        if (not equivalent(result, payload) or type(result.get("id")) is not int
                or result["id"] <= 0):
            raise SystemExit("Creation response needs inspection in GitHub; do not blindly retry.")
        actual = api("GET", "/repos/" + REPOSITORY + "/rulesets/" + str(result["id"]))
        if not equivalent(actual, payload) or actual.get("id") != result["id"]:
            raise SystemExit("Saved rule needs inspection in GitHub; no automatic replacement or deletion.")
        print("Verified " + label + " protection: https://github.com/" + REPOSITORY + "/settings/rules/" + str(result["id"]))


if __name__ == "__main__":
    main()
