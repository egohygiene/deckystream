#!/usr/bin/env python3
"""Prepare exact qualified release bytes; publish only a separately approved plan.

No command runs downloaded payloads. `plan` is read-only against GitHub. The
approval template contains no approvals, ownership claims or device evidence.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "egohygiene/deckystream"
REPOSITORY_ID = 1467389697
API = "/repos/" + REPOSITORY
WORKFLOWS = tuple(".github/workflows/" + name + ".yml" for name in
                  ("build", "coverage", "lint", "goreleaser", "steam-deck", "docs-preview"))
CODEQL = "dynamic/github-code-scanning/codeql"
SECURITY_APP_ID = 57789
SECURITY_APP_SLUG = "github-advanced-security"
LANGUAGES = {"actions", "c-cpp", "go", "javascript-typescript", "python"}
LIMIT = 512 * 1024 * 1024
CRITICAL_STEPS = {
    ".github/workflows/steam-deck.yml": (
        "Check the canonical candidate version", "Go protocol, race, static and vulnerability checks",
        "Installer, backend and panel checks", "Qualify the complete primary standard-plugin build",
        "Package compatibility archive and updater twice", "Audit actual artifacts and reproduce unsigned supply-chain evidence",
        "Reproduce and qualify the unpublished Desktop bootstrap delivery", "Actual package browser checks",
        "Native audio and app-filtered capture checks"),
    ".github/workflows/goreleaser.yml": (
        "Check the canonical candidate version", "Non-publishing release configuration and snapshot",
        "Audit generic archives and reproduce unsigned inventories", "Audit Linux package contents and reproduce unsigned inventories",
        "Exercise native Linux amd64 package managers without network or OBS", "Verify unprivileged Linux CLI installation without OBS"),
    ".github/workflows/docs-preview.yml": ("Check shared funding metadata and build offline preview",),
    ".github/workflows/coverage.yml": ("Race and coverage",),
    CODEQL: ("Perform CodeQL Analysis",),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "Duplicate release JSON key")
        result[key] = value
    return result


def document(data):
    result = json.loads(data, object_pairs_hook=pairs)
    require(isinstance(result, dict), "Expected release JSON object")
    return result


def safe_name(name):
    require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,179}", name),
            "Unsafe release asset name")
    return name


def read_file(path, maximum=LIMIT):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)), "Linked release path refused")
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= maximum,
            "Release input must be a bounded regular file")
    return path.read_bytes()


class GitHub:
    """Use ordinary injected/owner gh authentication without exposing it."""
    def call(self, method, path, body=None, *, allow_missing=False):
        command = ["gh", "api", "--hostname", "github.com", "--method", method, path]
        if body is not None:
            command += ["--input", "-"]
        result = subprocess.run(command, input=encoded(body) if body is not None else None,
                                capture_output=True, timeout=90)
        if result.returncode:
            if allow_missing and method == "GET" and re.search(rb"\b404\b", result.stderr):
                return None
            raise ValueError("GitHub request failed; inspect the exact tag/release before retrying. No automatic overwrite or retry.")
        return json.loads(result.stdout) if result.stdout.strip() else None

    def download(self, path, destination):
        with Path(destination).open("xb") as stream:
            result = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET",
                "-H", "Accept: application/octet-stream", path], stdout=stream, stderr=subprocess.PIPE, timeout=180)
        require(result.returncode == 0, "GitHub binary download failed; staged files are preserved")
        require(Path(destination).stat().st_size <= LIMIT, "GitHub artifact exceeded its bound")

    def upload(self, tag, path):
        result = subprocess.run(["gh", "release", "upload", tag, str(path), "--repo", REPOSITORY],
                                capture_output=True, timeout=180)
        require(result.returncode == 0, "Asset upload stopped; inspect the retained matching draft before a deliberate retry")


def pages(github, path, key=None):
    result = []
    for page in range(1, 11):
        value = github.call("GET", path + ("&" if "?" in path else "?") + f"per_page=100&page={page}")
        rows = value[key] if key else value
        require(isinstance(rows, list), "Unexpected GitHub collection")
        result.extend(rows)
        if len(rows) < 100:
            return result
    raise ValueError("GitHub collection exceeded the reviewed pagination bound")


def source_identity(revision):
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "Use the full lowercase selected commit")
    command = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    require(command("rev-parse", "HEAD") == revision and not command("status", "--porcelain"),
            "Check out and commit the exact clean release source first")
    spec = importlib.util.spec_from_file_location("release_contract", ROOT / "scripts/release_version.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.contract(ROOT)


def exact_main(github, revision):
    repository = github.call("GET", API)
    require(repository.get("id") == REPOSITORY_ID and repository.get("full_name") == REPOSITORY
            and repository.get("default_branch") == "main" and repository.get("archived") is False,
            "Exact active repository identity changed")
    branch = github.call("GET", API + "/branches/main")
    require(branch.get("commit", {}).get("sha") == revision, "Main moved; prepare and review a fresh exact-source plan")


def execution_order(run):
    """A rerun reuses its run ID; queued execution freshness uses updated_at."""
    require(type(run.get("id")) is int and run["id"] > 0
            and type(run.get("run_attempt")) is int and run["run_attempt"] > 0,
            "Qualification run/attempt identity is missing or invalid")
    updated = run.get("updated_at")
    require(isinstance(updated, str), "Qualification execution timestamp is missing")
    try:
        stamp = datetime.fromisoformat(updated.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Qualification execution timestamp is invalid") from None
    require(stamp.tzinfo is not None, "Qualification execution timestamp needs its time zone")
    return stamp, run["id"], run["run_attempt"]


def qualification(github, revision):
    runs = pages(github, API + "/actions/runs?head_sha=" + revision, "workflow_runs")
    selected = {}
    for path in (*WORKFLOWS, CODEQL):
        matches = [r for r in runs if r.get("path") == path and r.get("head_sha") == revision
                   and r.get("head_repository", {}).get("full_name") == REPOSITORY
                   and r.get("event") in ({"dynamic"} if path == CODEQL else {"push", "workflow_dispatch"})]
        require(matches, "Missing exact-source qualification: " + path)
        ordered = [(execution_order(row), row) for row in matches]
        latest = max(order[0] for order, _ in ordered)
        # GitHub timestamps have finite resolution. A queued/failed rerun in
        # the same timestamp bucket cannot be hidden by another successful ID.
        require(all(row.get("status") == "completed" and row.get("conclusion") == "success"
                    for order, row in ordered if order[0] == latest),
                "Latest qualification is not a completed pass: " + path)
        _, run = max(ordered, key=lambda item: item[0])
        require(run.get("status") == "completed" and run.get("conclusion") == "success",
                "Latest qualification is not a completed pass: " + path)
        jobs = pages(github, API + "/actions/runs/" + str(run["id"]) + "/jobs", "jobs")
        require(jobs and all(j.get("conclusion") in {"success", "skipped"} for j in jobs),
                "Qualification jobs did not pass: " + path)
        for job in jobs:
            if job.get("conclusion") == "skipped":
                require(path.endswith("/lint.yml") and job.get("name") == "dependency-review",
                        "Unexpected skipped qualification job")
            else:
                require(job.get("head_sha") == revision and job.get("steps")
                        and any(s.get("conclusion") == "success" and s.get("name") != "Set up job"
                                for s in job["steps"]), "Zero-step or mismatched qualification job")
                steps = {s["name"]: s.get("conclusion") for s in job["steps"]}
                require(all(steps.get(name) == "success" for name in CRITICAL_STEPS.get(path, ())),
                        "A required qualification stage did not execute successfully: " + path)
                if path.endswith("/build.yml"):
                    require(any("go test" in name and result == "success" for name, result in steps.items()),
                            "Native Go tests did not execute")
                if path.endswith("/lint.yml"):
                    require(steps.get("Formatting") == "success" and
                            all(any(command in name and result == "success" for name, result in steps.items())
                                for command in ("go vet", "staticcheck ./")), "Static/security checks did not execute")
        if path.endswith("/build.yml"):
            require({j["name"] for j in jobs} >= {"build (ubuntu-24.04)", "build (macos-15)", "build (windows-2025)"},
                    "Required native build platforms are missing")
        if path == CODEQL:
            require({"Analyze (" + language + ")" for language in LANGUAGES} <= {j["name"] for j in jobs},
                    "CodeQL language matrix is incomplete")
        selected[path] = {"id": run["id"], "attempt": run.get("run_attempt", 1), "url": run["html_url"]}
    checks = pages(github, API + "/commits/" + revision + "/check-runs", "check_runs")
    security = [c for c in checks if c.get("name") == "CodeQL"
                and c.get("head_sha") == revision
                and c.get("app", {}).get("slug") == SECURITY_APP_SLUG
                and c.get("app", {}).get("id") == SECURITY_APP_ID
                and c.get("app", {}).get("owner", {}).get("login") == "github"]
    require(security and max(security, key=lambda c: c["id"]).get("conclusion") == "success"
            and max(security, key=lambda c: c["id"]).get("status") == "completed",
            "The separate exact-source CodeQL security result did not pass")
    return selected


def unpack(raw, destination):
    total = 0
    seen = set()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(len(archive.infolist()) <= 2048, "Too many workflow artifact entries")
        for info in archive.infolist():
            name = info.filename.rstrip("/")
            path = PurePosixPath(name)
            require(name and not path.is_absolute() and "\\" not in name and ":" not in name
                    and all(p not in {"", ".", ".."} for p in name.split("/")) and name not in seen,
                    "Unsafe or duplicate workflow artifact path")
            seen.add(name)
            mode = info.external_attr >> 16
            require(not info.flag_bits & 1 and stat.S_IFMT(mode) in {0, stat.S_IFREG, stat.S_IFDIR},
                    "Linked/encrypted workflow artifact refused")
            total += info.file_size
            require(info.file_size <= LIMIT and total <= 2 * LIMIT, "Workflow artifact expansion exceeded bounds")
            target = destination.joinpath(*path.parts)
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True, mode=0o700)
            else:
                target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                with target.open("xb") as stream:
                    stream.write(archive.read(info))
                target.chmod(0o600)


def artifact(github, run, name, work):
    rows = pages(github, API + "/actions/runs/" + str(run["id"]) + "/artifacts", "artifacts")
    matches = [a for a in rows if a.get("name") == name]
    require(len(matches) == 1 and not matches[0].get("expired")
            and 0 < matches[0].get("size_in_bytes", 0) <= LIMIT, "Missing, expired or ambiguous qualified artifact")
    target = work / name
    target.mkdir(mode=0o700)
    archive = work / (name + ".zip")
    github.download(API + "/actions/artifacts/" + str(matches[0]["id"]) + "/zip", archive)
    unpack(read_file(archive), target)
    return target


def maintained(name):
    spec = importlib.util.spec_from_file_location("publication_" + name.replace("-", "_"), ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def delivery_assets(directory, revision, version):
    manifests = list(directory.rglob("installer-manifest.json"))
    require(len(manifests) == 1, "Qualified installer delivery is ambiguous or absent")
    folder = manifests[0].parent
    manifest_raw = read_file(manifests[0], 4 * 1024 * 1024)
    manifest = document(manifest_raw)
    require(manifest.get("repository") == REPOSITORY and manifest.get("revision") == revision
            and manifest.get("version") == version and manifest.get("dirty") is False
            and manifest.get("platform") == "linux/amd64", "Qualified installer delivery identity mismatch")
    files = {}
    for name, row in manifest["artifacts"].items():
        safe_name(name)
        data = read_file(folder / name)
        require(row == {"sha256": sha(data), "size": len(data)}, "Qualified installer asset changed: " + name)
        files[name] = data
    files["installer-manifest.json"] = manifest_raw
    audit = maintained("prepare-installer-release")
    audit.AUDIT.verify_checksum_list(read_file(folder / "INSTALLER-SHA256SUMS"), files)
    files["INSTALLER-SHA256SUMS"] = read_file(folder / "INSTALLER-SHA256SUMS")
    runtime = folder / ("deckystream-deck_" + version + "_linux_amd64.tar.gz")
    observed, payload, selected = audit.inspect_runtime(runtime, revision)
    require(observed == version, "Runtime version mismatch")
    with tempfile.TemporaryDirectory(prefix="deckystream-primary-audit-") as temp:
        primary = Path(temp)
        for name in ("deckystream-decky.zip", "build-receipt.json"):
            (primary / name).write_bytes(files[name])
        (primary / "SHA256SUMS").write_text(sha(files["deckystream-decky.zip"]) + "  deckystream-decky.zip\n")
        audit.inspect_primary(primary, version, revision, files["deckystream-decky.zip"])
    epoch = int(subprocess.check_output(["git", "-C", str(ROOT), "show", "-s", "--format=%ct", revision]))
    audit.inspect_bootstrap(folder / "deckystream-install.pyz", version, revision, epoch)
    audit.audit_material(folder, version, revision, selected)
    require(files["deckystream-source_" + version + ".tar.gz"] == audit.source_archive(revision, version),
            "Preferred source archive differs from the selected commit")
    return files


def generic_assets(directory, revision, version, work):
    metadata = list(directory.rglob("metadata.json"))
    require(len(metadata) == 1, "Qualified generic artifact root is ambiguous or absent")
    folder = metadata[0].parent
    summaries = []
    for name in ("generic", "nfpm"):
        output = work / (name + "-publication-audit")
        result = subprocess.run(["python3", str(ROOT / "scripts" / (name + "-release.py")), "audit", "--candidate",
            "--revision", revision, "--artifacts", str(folder), "--output", str(output)],
            cwd=ROOT, capture_output=True, timeout=240)
        require(result.returncode == 0, "Maintained canonical " + name + " audit failed; no downloaded code was run")
        summaries.append((output, document(read_file(output / "SUMMARY.json"))))
    result, evidence = {}, {"metadata.json": read_file(metadata[0]), "checksums.txt": read_file(folder / "checksums.txt")}
    for output, summary in summaries:
        require(summary.get("version") == version and summary.get("source", {}).get("revision") == revision
                and summary.get("artifact_mode") == "canonical-candidate" and summary.get("integrity") == "passed",
                "Generic/NFPM canonical audit identity mismatch")
        records = summary.get("archives", summary.get("packages", []))
        require(len(records) == (20 if "archives" in summary else 15), "Generic/package matrix is incomplete")
        for row in records:
            name = safe_name(row["name"])
            data = read_file(folder / name)
            require(sha(data) == row["sha256"] and name not in result, "Generic artifact collision or hash mismatch")
            result[name] = data
        for path in output.iterdir():
            evidence[output.name + "/" + safe_name(path.name)] = read_file(path)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, data in sorted(evidence.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, data)
    result["deckystream-generic-evidence_" + version + ".zip"] = stream.getvalue()
    result["checksums.txt"] = read_file(folder / "checksums.txt")
    return result


def changelog_notes(changelog, info, revision):
    headings = list(re.finditer(r"(?m)^## " + re.escape(info["version"]) + r"(?:[ \t].*)?$", changelog))
    require(len(headings) == 1, "Review and merge the exact canonical version's changelog proposal before preparing publication")
    start = headings[0].end()
    next_heading = re.search(r"(?m)^## ", changelog[start:])
    end = start + next_heading.start() if next_heading else len(changelog)
    section = "\n".join(line for line in changelog[start:end].splitlines()
                        if not line.strip().startswith("<!-- deckystream-release-")).strip()
    require(all("### " + name in section for name in
                ("User-visible changes", "Compatibility and security", "Internal work")),
            "Release notes must retain the three reviewed change categories")
    status = ("Release candidate for testing. Select the preview channel explicitly; stable-default installation and updates exclude this RC. "
              "Actual Steam Deck/controller/headset/provider acceptance remains separately recorded, not implied by RC publication."
              if info["channel"] == "preview" else
              "Stable release. Publication requires a separately recorded owner/device acceptance decision for these exact stable source and version bytes.")
    return ("# deckystream " + info["tag"] + "\n\nSource: https://github.com/" + REPOSITORY + "/tree/" + revision
            + "\n\n" + status + "\n\n" + section + "\n\n"
            "Installation: use the reviewed INSTALL-COMMAND.txt in this release, or the standard deckystream-decky.zip for direct Decky installation. "
            "GitHub source archives and outer Actions bundles are not the installable plugin. OBS/dependency installation remains explicitly consented; installation never starts a broadcast.\n\n"
            "Integrity metadata is intentionally unsigned: supplied SHA256 manifests, SPDX inventories and self-reported provenance are not an independent publisher signature. "
            "Retained notices and source accompany these assets; no Decky Store admission, perpetual compatibility or support SLA is claimed.\n")


def plan(revision, output, github):
    source = source_identity(revision)
    info = {key: source[key] for key in ("version", "tag", "channel")}
    history = subprocess.check_output(["git", "-C", str(ROOT), "show", revision + ":CHANGELOG.md"])
    require(len(history) <= 1024 * 1024, "Source changelog exceeds its reviewed size bound")
    notes = changelog_notes(history.decode(), info, revision)
    exact_main(github, revision)
    runs = qualification(github, revision)
    output = Path(output).absolute()
    require(not output.exists() and not output.is_relative_to(ROOT) and not ROOT.is_relative_to(output)
            and not any(p.is_symlink() for p in output.parents), "Use a new safe plan directory outside the checkout")
    with tempfile.TemporaryDirectory(prefix="deckystream-publication-input-") as temporary:
        work = Path(temporary)
        candidate = artifact(github, runs[".github/workflows/steam-deck.yml"], "deckystream-candidate-" + revision, work)
        generic = artifact(github, runs[".github/workflows/goreleaser.yml"], "deckystream-generic-qualified-" + revision, work)
        assets = delivery_assets(candidate, revision, info["version"])
        extra = generic_assets(generic, revision, info["version"], work)
        require(not set(assets) & set(extra), "Installer/generic release asset collision")
        assets.update(extra)
    exact_main(github, revision)
    value = {"schema": "deckystream.publication-plan/v1", "repository": REPOSITORY,
        "revision": revision, **info, "qualification": runs,
        "release_notes": notes,
        "assets": {name: {"sha256": sha(data), "size": len(data)} for name, data in sorted(assets.items())},
        "publication": "not performed", "limits": "Unsigned integrity/automation evidence; actual rights, publisher and owner/device decisions are separate."}
    output.mkdir(mode=0o700)
    (output / "assets").mkdir(mode=0o700)
    for name, data in assets.items():
        (output / "assets" / safe_name(name)).write_bytes(data)
        (output / "assets" / name).chmod(0o600)
    raw = encoded(value)
    (output / "plan.json").write_bytes(raw)
    (output / "plan.sha256").write_text(sha(raw) + "\n")
    template = {"schema": "deckystream.publication-approval/v1", "repository": REPOSITORY,
        "revision": revision, "version": info["version"], "plan_sha256": sha(raw),
        "decision": None, "approved_by": None, "approved_at": None, "evidence": None,
        "rights": None, "publisher": None, "contact": None, "signing": None, "device_acceptance": None}
    (output / "approval-template.json").write_bytes(encoded(template))
    return value


def validated_plan(directory):
    directory = Path(directory).absolute()
    raw = read_file(directory / "plan.json", 4 * 1024 * 1024)
    require(read_file(directory / "plan.sha256", 1024).decode().strip() == sha(raw), "Publication plan checksum differs")
    value = document(raw)
    require(value.get("schema") == "deckystream.publication-plan/v1" and value.get("repository") == REPOSITORY,
            "Unexpected publication plan contract")
    require(isinstance(value.get("release_notes"), str) and 0 < len(value["release_notes"]) <= 128 * 1024,
            "Approved source-derived release notes are missing or excessive")
    actual = {p.name for p in (directory / "assets").iterdir()}
    require(actual == set(value["assets"]) and actual, "Publication asset inventory differs")
    for name, expected in value["assets"].items():
        data = read_file(directory / "assets" / safe_name(name))
        require(expected == {"size": len(data), "sha256": sha(data)}, "Publication bytes changed: " + name)
    return value, sha(raw)


def approved(value, digest, approval):
    require(approval.get("schema") == "deckystream.publication-approval/v1" and
            all(approval.get(key) == value[key] for key in ("repository", "revision", "version"))
            and approval.get("plan_sha256") == digest and approval.get("decision") == "approve-publication",
            "Actual owner approval must bind this exact publication plan/source/version")
    require(all(isinstance(approval.get(k), str) and 0 < len(approval[k].strip()) <= 2048
                for k in ("approved_by", "approved_at", "evidence", "publisher", "contact")),
            "Actual reviewer/time/evidence/publisher/contact facts are required")
    try:
        stamp = datetime.fromisoformat(approval["approved_at"].replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Actual owner approval timestamp must be valid and include its time zone") from None
    require(stamp.tzinfo is not None and approval.get("rights") == "confirmed-for-this-plan"
            and approval.get("signing") == "unsigned-approved", "Real rights and unsigned policy decisions are required")
    if value["channel"] == "stable":
        device = approval.get("device_acceptance")
        require(isinstance(device, dict) and device.get("decision") == "accepted"
                and device.get("revision") == value["revision"] and device.get("version") == value["version"]
                and isinstance(device.get("evidence"), str) and device["evidence"].strip(),
                "Stable needs actual exact-version/source device acceptance evidence")


def tag_commit(github, tag):
    ref = github.call("GET", API + "/git/ref/tags/" + tag, allow_missing=True)
    if ref is None:
        return None
    item = ref.get("object", {})
    for _ in range(5):
        require(re.fullmatch(r"[0-9a-f]{40}", item.get("sha", "")), "Tag object does not identify a full source object")
        if item.get("type") == "commit":
            return item.get("sha")
        require(item.get("type") == "tag" and re.fullmatch(r"[0-9a-f]{40}", item.get("sha", "")), "Unsupported tag object")
        item = github.call("GET", API + "/git/tags/" + item["sha"]).get("object", {})
    raise ValueError("Release tag exceeded its annotated-tag bound")


def revalidate_plan(value, digest, github):
    # A self-rehashed local plan is not a source attestation. Reconstruct it from
    # the exact qualified workflow artifacts and maintained source auditors.
    with tempfile.TemporaryDirectory(prefix="deckystream-approved-plan-check-") as temporary:
        fresh = plan(value["revision"], Path(temporary) / "plan", github)
        require(sha(encoded(fresh)) == digest, "Approved plan differs from current qualified source artifacts")


def publish(directory, approval_file, confirm, github):
    value, digest = validated_plan(directory)
    require(confirm == "publish " + value["tag"] + " " + value["revision"], "Use the exact deliberate publication confirmation")
    approved(value, digest, document(read_file(approval_file, 1024 * 1024)))
    source = source_identity(value["revision"])
    require(all(value.get(key) == source[key] for key in ("version", "tag", "channel")), "Source version/tag/channel changed")
    exact_main(github, value["revision"])
    require(qualification(github, value["revision"]) == value["qualification"], "Qualification changed; review a fresh plan")
    revalidate_plan(value, digest, github)
    require(qualification(github, value["revision"]) == value["qualification"], "Qualification changed during artifact verification")
    require(tag_commit(github, value["tag"]) in (None, value["revision"]), "Existing tag identifies another source; never move it")
    marker = "<!-- deckystream-publication-plan:" + digest + " -->"
    body = value["release_notes"] + "\n\n" + marker
    releases = pages(github, API + "/releases")
    matching = [r for r in releases if r.get("tag_name") == value["tag"]]
    require(len(matching) <= 1, "Multiple matching releases need inspection")
    if matching:
        release = matching[0]
        require(release.get("body") == body and release.get("target_commitish") == value["revision"]
                and release.get("prerelease") is (value["channel"] == "preview"), "Existing release conflicts with this exact plan")
    else:
        release = github.call("POST", API + "/releases", {"tag_name": value["tag"], "target_commitish": value["revision"],
            "name": "deckystream " + value["version"], "body": body,
            "draft": True, "prerelease": value["channel"] == "preview", "make_latest": "false"})
        require(release.get("draft") is True, "Draft creation outcome needs inspection; no upload or automatic retry")
    require(type(release.get("id")) is int and release["id"] > 0, "Release creation outcome needs inspection")
    require(release.get("tag_name") == value["tag"] and release.get("target_commitish") == value["revision"]
            and release.get("body") == body and release.get("prerelease") is (value["channel"] == "preview"),
            "Saved release identity differs; inspect it before any upload")
    assets = pages(github, API + "/releases/" + str(release["id"]) + "/assets")
    names = [a.get("name") for a in assets]
    require(len(names) == len(set(names)) and set(names) <= set(value["assets"]), "Remote release has unexpected/duplicate assets")
    with tempfile.TemporaryDirectory(prefix="deckystream-release-readback-") as temporary:
        for asset in assets:
            expected = value["assets"][asset["name"]]
            require(asset.get("size") == expected["size"] and type(asset.get("id")) is int, "Remote release asset metadata conflicts")
            path = Path(temporary) / safe_name(asset["name"])
            github.download(API + "/releases/assets/" + str(asset["id"]), path)
            require(sha(read_file(path)) == expected["sha256"], "Remote release asset bytes conflict; never clobber")
    missing = set(value["assets"]) - set(names)
    if not release.get("draft"):
        require(not missing and tag_commit(github, value["tag"]) == value["revision"], "Published release is incomplete or its tag moved")
        return {"outcome": "already-published-identical", "url": release["html_url"]}
    for name in sorted(missing):
        exact_main(github, value["revision"])
        require(tag_commit(github, value["tag"]) in (None, value["revision"]), "Tag changed; stop before uploading")
        github.upload(value["tag"], Path(directory) / "assets" / name)
    # Re-enter validation/readback without uploading anything a second time.
    complete = pages(github, API + "/releases/" + str(release["id"]) + "/assets")
    require({a["name"] for a in complete} == set(value["assets"]), "Draft upload is incomplete; preserve it for explicit retry")
    with tempfile.TemporaryDirectory(prefix="deckystream-final-readback-") as temporary:
        for asset in complete:
            expected = value["assets"][asset["name"]]
            path = Path(temporary) / safe_name(asset["name"])
            github.download(API + "/releases/assets/" + str(asset["id"]), path)
            require(asset.get("size") == expected["size"] and sha(read_file(path)) == expected["sha256"], "Draft readback mismatch")
    exact_main(github, value["revision"])
    require(tag_commit(github, value["tag"]) in (None, value["revision"]), "Tag changed before publication")
    require(qualification(github, value["revision"]) == value["qualification"], "Qualification changed before publication; preserve the draft")
    published = github.call("PATCH", API + "/releases/" + str(release["id"]),
        {"draft": False, "prerelease": value["channel"] == "preview",
         "make_latest": "true" if value["channel"] == "stable" else "false"})
    require(published.get("draft") is False and published.get("tag_name") == value["tag"]
            and published.get("prerelease") is (value["channel"] == "preview")
            and tag_commit(github, value["tag"]) == value["revision"], "Publication outcome needs inspection; do not blindly retry")
    return {"outcome": "published", "url": published["html_url"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("plan")
    prepare.add_argument("--revision", required=True)
    prepare.add_argument("--output", required=True, type=Path)
    execute = commands.add_parser("publish")
    execute.add_argument("--plan", required=True, type=Path)
    execute.add_argument("--approval", required=True, type=Path)
    execute.add_argument("--confirm", required=True)
    args = parser.parse_args()
    try:
        result = plan(args.revision, args.output, GitHub()) if args.action == "plan" else publish(args.plan, args.approval, args.confirm, GitHub())
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        parser.exit(1, "Publication stopped: " + str(error) + "\nExisting local plans and remote drafts are preserved; inspect them before an explicit retry.\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
