#!/usr/bin/env python3
"""Prepare a version/changelog PR; never create a release, tag or deployment.

Default output is a local plan. --apply writes a generated branch using an
explicit lease, opens/updates its review PR, then dispatches nonpublishing CI.
The existing source checkout/index remain untouched.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "egohygiene/deckystream"
REPOSITORY_ID = 1467389697
MARKER = "<!-- deckystream-release-proposal/v1 -->"
BEGIN, END = "<!-- deckystream-release-managed:begin -->", "<!-- deckystream-release-managed:end -->"
WORKFLOWS = ("build.yml", "coverage.yml", "lint.yml", "goreleaser.yml", "steam-deck.yml", "docs-preview.yml")
MAX_COMMITS = 200


def version_module():
    spec = importlib.util.spec_from_file_location("proposal_version", ROOT / "scripts/release_version.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def command(args, *, data=None, root=ROOT, env=None):
    try:
        result = subprocess.run(args, cwd=root, input=data, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=env, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("Command could not finish; inspect the preserved branch/PR before retrying") from None
    if result.returncode:
        raise ValueError("Command refused; inspect Git/GitHub access and the preserved branch/PR before retrying")
    return result.stdout


class GitHub:
    def call(self, method, path, body=None):
        args = ["gh", "api", "--hostname", "github.com", "--method", method, path]
        if body is not None:
            args += ["--input", "-"]
        raw = command(args, data=json.dumps(body).encode() if body is not None else None)
        return json.loads(raw) if raw.strip() else None


def git(*args, root=ROOT, data=None, env=None):
    return command(["git", *args], root=root, data=data, env=env)


def require_push_remote(root):
    remotes = git("remote", "get-url", "--push", "--all", "origin", root=root).decode().splitlines()
    allowed = {"https://github.com/egohygiene/deckystream.git", "https://github.com/egohygiene/deckystream",
               "git@github.com:egohygiene/deckystream.git", "ssh://git@github.com/egohygiene/deckystream.git"}
    if len(remotes) != 1 or remotes[0] not in allowed:
        raise ValueError("Origin must have one exact deckystream GitHub push destination; no other repository is modified")


def classify(commits):
    groups = {"User-visible changes": [], "Compatibility and security": [], "Internal work": []}
    for row in commits:
        revision, subject = row["sha"], row["subject"]
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("Commit identity is not a full lowercase SHA")
        if "chore(release): prepare" in row.get("message", subject):
            continue
        subject = " ".join(subject.split())[:240]
        if not subject:
            continue
        if (re.match(r"(?:security|build\(deps[^)]*\)|fix\((?:deps|security)[^)]*\))[:!]", subject, re.I)
                or re.match(r"[A-Za-z][A-Za-z0-9-]*(?:\([^)]*\))?!:", subject)
                or "BREAKING CHANGE" in row.get("message", "")):
            group = "Compatibility and security"
        elif re.match(r"(?:feat|fix|perf)(?:\([^)]*\))?[:!]", subject, re.I):
            group = "User-visible changes"
        else:
            group = "Internal work"
        # These are public commit summaries, not inferred release or acceptance facts.
        groups[group].append(f"- {subject} ([{revision[:7]}](https://github.com/{REPOSITORY}/commit/{revision}))")
    return groups


def changelog(existing, version, commits):
    if not existing.startswith("# Changelog\n"):
        raise ValueError("Preserve the existing CHANGELOG.md header/history")
    marker = "<!-- deckystream-release-version:" + version + " -->"
    end_marker = "<!-- deckystream-release-version:end:" + version + " -->"
    section = "## " + version + " — unreleased proposal\n\n" + marker + "\n\n"
    section += "Prepared source notes; not publication, device acceptance or a support promise. Review categories and wording before merging.\n\n"
    for heading, lines in classify(commits).items():
        section += "### " + heading + "\n\n" + ("\n".join(lines) if lines else "- No separately classified changes in this proposal.") + "\n\n"
    section += end_marker + "\n\n"
    if marker in existing:
        if existing.count(marker) != 1 or existing.count(end_marker) != 1:
            raise ValueError("Duplicate managed changelog section")
        start = existing.rfind("\n## ", 0, existing.index(marker))
        if start < 0:
            raise ValueError("Managed changelog section has no heading")
        end = existing.index(end_marker, existing.index(marker)) + len(end_marker)
        return existing[:start + 1] + section + existing[end:].lstrip("\n")
    # Leave every byte of the original history below the new release proposal.
    return "# Changelog\n\n" + section + existing[len("# Changelog\n"):].lstrip("\n")


def next_version(current, published):
    module = version_module()
    module.validate_version(current)
    if not published:
        return current
    match = re.fullmatch(r"(\d+\.\d+\.\d+)-rc\.(\d+)", current)
    if match:
        return match.group(1) + "-rc." + str(int(match.group(2)) + 1)
    if "-" in current:
        raise ValueError("Select the next prerelease version explicitly")
    major, minor, patch = map(int, current.split("."))
    return f"{major}.{minor}.{patch + 1}"


def proposal_files(root, version, commits):
    module = version_module()
    module.validate_version(version)
    current = module.read_version(root)
    if module.version_key(version) < module.version_key(current):
        raise ValueError("A release proposal cannot move VERSION backward")
    files = module.mirrored_bytes(root, version=version)
    files["VERSION"] = (version + "\n").encode()
    files["CHANGELOG.md"] = changelog((root / "CHANGELOG.md").read_text(), version, commits).encode()
    return files


def body(version, head):
    return (BEGIN + "\n" + MARKER + "\n<!-- deckystream-release-managed-head:" + head + " -->\n"
        "## Proposed deckystream v" + version + "\n\n"
        "This PR updates the canonical VERSION, generated npm mirrors and existing changelog. "
        "Categories are proposed from public commit summaries: review the actual diff and notes. "
        "Merging this PR does not publish, create a tag, deploy or pass device acceptance.\n\n"
        "The default workflow token cannot trigger ordinary PR workflows. The proposal helper explicitly "
        "dispatches the six existing nonpublishing workflows. Default CodeQL setup has its own trigger; "
        "a missing scan is not a pass. A human/App-authenticated source event can trigger ordinary PR CI, "
        "and publication always requires fresh exact-main qualification including CodeQL afterward.\n\n"
        "After review and merge, use the manual release preparation workflow. Publication additionally "
        "requires an actual owner packet bound to the prepared plan; stable needs actual device acceptance.\n" + END)


def managed_body(existing, replacement):
    if existing.count(BEGIN) != 1 or existing.count(END) != 1 or MARKER not in existing:
        raise ValueError("Existing proposal is not an exact managed PR; preserve it for inspection")
    start, end = existing.index(BEGIN), existing.index(END) + len(END)
    return existing[:start] + replacement + existing[end:]


def commit_message(version):
    return "chore(release): prepare v" + version + "\n\n[deckystream-release-proposal]\n"


def reusable_head(github, head, tree, revision, version):
    value = github.call("GET", "/repos/" + REPOSITORY + "/git/commits/" + head)
    return (value.get("tree", {}).get("sha") == tree
            and [row.get("sha") for row in value.get("parents", [])] == [revision]
            and value.get("message", "").strip() == commit_message(version).strip())


def prepare(root=ROOT, requested=None, github=None):
    root = Path(root)
    github = github or GitHub()
    repository = github.call("GET", "/repos/" + REPOSITORY)
    if (repository.get("id") != REPOSITORY_ID or repository.get("full_name") != REPOSITORY
            or repository.get("default_branch") != "main" or repository.get("archived")):
        raise ValueError("Exact repository/main identity mismatch")
    revision = git("rev-parse", "HEAD", root=root).decode().strip()
    main = github.call("GET", "/repos/" + REPOSITORY + "/branches/main")["commit"]["sha"]
    if revision != main or git("status", "--porcelain", root=root).strip():
        raise ValueError("Prepare a proposal from the current clean main source")
    releases = github.call("GET", "/repos/" + REPOSITORY + "/releases?per_page=100")
    if not isinstance(releases, list) or len(releases) >= 100:
        raise ValueError("Review the bounded published release history before proposing")
    published = [row for row in releases if row.get("draft") is False]
    module = version_module()
    current = module.read_version(root)
    version = requested or next_version(current, any(row.get("tag_name") == "v" + current for row in published))
    module.validate_version(version)
    for row in published:
        tag = row.get("tag_name")
        if not isinstance(tag, str) or not tag.startswith("v"):
            raise ValueError("Published history contains an unsupported version tag")
        module.validate_version(tag[1:])
        if row.get("prerelease") is not ("-" in tag[1:]):
            raise ValueError("Published version and prerelease flag disagree")
        if module.version_key(version) <= module.version_key(tag[1:]):
            raise ValueError("The proposed version must follow every published version; select it explicitly")
    last = max(published, key=lambda row: module.version_key(row["tag_name"][1:]))["tag_name"] if published else None
    revision_range = last + "..HEAD" if last else "HEAD"
    count = int(git("rev-list", "--count", revision_range, root=root))
    if count > MAX_COMMITS:
        raise ValueError("More than 200 commits need a curated release-history review")
    raw = git("log", "--reverse", "--format=%H%x00%s%x00%B%x00", revision_range, root=root).decode()
    fields = raw.split("\0")
    commits = []
    for index in range(0, len(fields) - 1, 3):
        if index + 2 < len(fields):
            commits.append({"sha": fields[index].strip(), "subject": fields[index + 1], "message": fields[index + 2]})
    files = proposal_files(root, version, commits)
    return {"version": version, "revision": revision, "branch": "automation/release-v" + version,
            "files": files, "commits": len(commits), "publication": "not performed"}


def apply(plan, root=ROOT, github=None):
    root = Path(root)
    github = github or GitHub()
    require_push_remote(root)
    branch, revision, version = (plan[key] for key in ("branch", "revision", "version"))
    if set(plan["files"]) != {"VERSION", "CHANGELOG.md", "steamdeck/decky/package.json", "steamdeck/decky/package-lock.json"}:
        raise ValueError("Unexpected release proposal file inventory")
    if not re.fullmatch(r"automation/release-v[0-9A-Za-z.-]{1,80}", branch):
        raise ValueError("Unexpected generated release branch")
    existing = github.call("GET", "/repos/" + REPOSITORY + "/pulls?state=open&base=main&head=egohygiene:" + branch)
    if not isinstance(existing, list) or len(existing) > 1:
        raise ValueError("Inspect ambiguous existing release proposals")
    old = existing[0] if existing else None
    expected = ""
    if old:
        match = re.search(r"<!-- deckystream-release-managed-head:([0-9a-f]{40}) -->", old.get("body") or "")
        if (match is None or MARKER not in old["body"]
                or old["head"]["ref"] != branch or old["head"].get("repo", {}).get("full_name") != REPOSITORY
                or old["base"]["ref"] != "main"):
            raise ValueError("Existing proposal was edited outside automation; preserve it for review")
        expected = match.group(1)
    # A private temporary index creates the proposed commit without touching
    # the source worktree or its normal index. No extra checkout/worktree.
    with tempfile.TemporaryDirectory(prefix="deckystream-release-index-") as temporary:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temporary) / "index"))
        git("read-tree", revision, root=root, env=env)
        for name, data in sorted(plan["files"].items()):
            blob = git("hash-object", "-w", "--stdin", root=root, data=data).decode().strip()
            git("update-index", "--add", "--cacheinfo", "100644," + blob + "," + name, root=root, env=env)
        tree = git("write-tree", root=root, env=env).decode().strip()
    if tree == git("rev-parse", revision + "^{tree}", root=root).decode().strip():
        return {"outcome": "unchanged", "version": version, "publication": "not performed"}
    # Recheck main immediately before creating a commit/ref; publication will
    # independently require fresh main qualification after its actual merge.
    if github.call("GET", "/repos/" + REPOSITORY + "/branches/main")["commit"]["sha"] != revision:
        raise ValueError("Main moved; prepare a new proposal without overwriting this plan")
    remote = git("ls-remote", "--heads", "origin", "refs/heads/" + branch, root=root).decode().strip()
    remote_head = remote.split()[0] if remote else ""
    if remote_head and not re.fullmatch(r"[0-9a-f]{40}", remote_head):
        raise ValueError("Remote proposal identity is not a full SHA")
    if remote_head and reusable_head(github, remote_head, tree, revision, version):
        # Recover an identical pushed branch after interrupted PR creation/body
        # reporting. Reuse it without force-pushing or inventing new source.
        head = remote_head
    else:
        if remote_head != expected or old and old["head"]["sha"] != expected:
            raise ValueError("Proposal branch changed outside automation; preserve it for review")
        head = git("commit-tree", tree, "-p", revision, root=root,
                   data=commit_message(version).encode()).decode().strip()
        git("push", "--force-with-lease=refs/heads/" + branch + ":" + expected,
            "origin", head + ":refs/heads/" + branch, root=root)
    replacement = body(version, head)
    if old:
        pr = github.call("PATCH", "/repos/" + REPOSITORY + "/pulls/" + str(old["number"]),
                         {"body": managed_body(old["body"], replacement)})
    else:
        pr = github.call("POST", "/repos/" + REPOSITORY + "/pulls",
                         {"title": "chore(release): prepare v" + version, "head": branch,
                          "base": "main", "draft": True, "body": replacement})
    for workflow in WORKFLOWS:
        github.call("POST", "/repos/" + REPOSITORY + "/actions/workflows/" + workflow + "/dispatches", {"ref": branch})
    return {"outcome": "draft-proposed", "version": version, "revision": revision,
            "proposal_sha": head, "pull_request": pr["html_url"], "publication": "not performed",
            "codeql": "requires an actual supported source event; never inferred from dispatches"}


def request_checks(revision, root=ROOT, github=None):
    """Request existing CI, never substitute a dispatch for a passing result."""
    github = github or GitHub()
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Select the full lowercase main revision")
    repository = github.call("GET", "/repos/" + REPOSITORY)
    if repository.get("id") != REPOSITORY_ID or repository.get("full_name") != REPOSITORY:
        raise ValueError("Exact repository identity mismatch")
    if git("rev-parse", "HEAD", root=root).decode().strip() != revision or git("status", "--porcelain", root=root).strip():
        raise ValueError("Check out the exact clean source before requesting its checks")
    for workflow in WORKFLOWS:
        if github.call("GET", "/repos/" + REPOSITORY + "/branches/main")["commit"]["sha"] != revision:
            raise ValueError("Main moved; inspect requested runs and select its new source")
        github.call("POST", "/repos/" + REPOSITORY + "/actions/workflows/" + workflow + "/dispatches", {"ref": "main"})
    return {"outcome": "qualification-requested-not-passed", "revision": revision,
            "workflows": list(WORKFLOWS), "publication": "not performed",
            "codeql": "separate default scanning must actually succeed at this source"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="Explicit next canonical SemVer; default uses current/unpublished version")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--apply", action="store_true", help="push a generated branch and open/update its draft PR, never a release")
    actions.add_argument("--qualify-source", help="request the six existing nonpublishing workflows for exact clean main")
    args = parser.parse_args()
    try:
        if args.qualify_source:
            if args.version:
                raise ValueError("Qualification does not propose a version change")
            result = request_checks(args.qualify_source)
        else:
            plan = prepare(requested=args.version)
            result = apply(plan) if args.apply else {**{key: value for key, value in plan.items() if key != "files"},
                "outcome": "local-plan", "files": sorted(plan["files"]), "mutation": "not performed"}
        print(json.dumps(result, indent=2, sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError, subprocess.SubprocessError) as error:
        parser.exit(1, "Release proposal refused: " + str(error) + "\n")


if __name__ == "__main__":
    main()
