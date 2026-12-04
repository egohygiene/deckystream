#!/usr/bin/env python3
"""Review the selected branding's source, exports and notices without mutation.

This offline stdlib audit checks byte consistency. It cannot establish ownership,
human approval, trademark clearance, Identity compiler output or device quality.
Use the separately pinned Identity validator and raster drift check as documented.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
from datetime import datetime
import re
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PROPOSAL = ".identity/review/production-proposal.json"
KIT = "branding/aurora/"
MANIFEST = KIT + "aurora-manifest.json"
FULL_ZIP = "deckystream-aurora-kit.zip"
PNG_ZIP = "deckystream-aurora-png.zip"
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_ARCHIVE_BYTES = 32 * 1024 * 1024


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def relative(value):
    if (not isinstance(value, str) or not value or "\x00" in value
            or "\\" in value or "//" in value or value.endswith("/")
            or PurePosixPath(value).is_absolute()
            or any(part in {".", ".."} for part in value.split("/"))):
        raise ValueError("Unsafe repository-relative branding path")
    return value


def read(root, name):
    path = root / relative(name)
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("Brand review refuses linked path: " + name)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_FILE_BYTES:
        raise ValueError("Brand review requires a bounded single-link regular file: " + name)
    return path.read_bytes()


def pairs(rows):
    result = {}
    for key, value in rows:
        if key in result:
            raise ValueError("Duplicate branding JSON key: " + key)
        result[key] = value
    return result


def document(raw):
    value = json.loads(raw, object_pairs_hook=pairs)
    if not isinstance(value, dict):
        raise ValueError("Branding JSON needs an object")
    return value


def module(root, name):
    path = "scripts/" + name + ".py"
    read(root, path)
    spec = importlib.util.spec_from_file_location("branding_review_" + name.replace("-", "_"), root / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def members(raw, prefix, expected):
    result = {}
    total = 0
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        if len(infos) > 64:
            raise ValueError("Brand archive has too many entries")
        for info in infos:
            name = relative(info.filename)
            if not name.startswith(prefix + "/"):
                raise ValueError("Brand archive has an unexpected root")
            name = relative(name[len(prefix) + 1:])
            total += info.file_size
            mode = info.external_attr >> 16
            if (name in result or name not in expected or info.flag_bits & 1
                    or info.file_size > MAX_FILE_BYTES or total > MAX_ARCHIVE_BYTES
                    or stat.S_IFMT(mode) not in {0, stat.S_IFREG}):
                raise ValueError("Brand archive has an unsafe or unexpected member")
            payload = archive.read(info)
            if payload != expected[name]:
                raise ValueError("Brand archive member drift: " + name)
            result[name] = payload
    if set(result) != set(expected):
        raise ValueError("Brand archive is incomplete")
    return result


def check_review_state(proposal, root):
    state = proposal.get("status")
    approval = proposal.get("ownerApproval")
    if state == "proposed-owner-review":
        if approval is not None:
            raise ValueError("Proposed branding cannot claim owner approval")
        if any(row.get("humanApproval") is not None for row in proposal.get("artwork", [])):
            raise ValueError("Proposed artwork cannot claim human approval")
    elif state == "accepted-owner-review":
        if not isinstance(approval, dict) or not all(
                isinstance(approval.get(key), str) and approval[key].strip()
                for key in ("reviewedBy", "reviewedAt", "evidence")):
            raise ValueError("Accepted proposal needs the actual owner decision record")
        reviewed_at = datetime.fromisoformat(approval["reviewedAt"].replace("Z", "+00:00"))
        if reviewed_at.tzinfo is None:
            raise ValueError("Owner decision needs its actual time zone")
        read(root, approval["evidence"])
    else:
        raise ValueError("Unsupported branding proposal review state")
    return state


def audit(root=ROOT):
    root = Path(root).absolute()
    proposal_bytes = read(root, PROPOSAL)
    proposal = document(proposal_bytes)
    if proposal.get("schema") != "deckystream.brand-production-proposal/v1":
        raise ValueError("Unexpected branding proposal contract")
    review_state = check_review_state(proposal, root)
    project = document(read(root, ".identity/identity.json"))["project"]
    if proposal["project"] != {key: project[key] for key in ("id", "displayName", "repository")}:
        raise ValueError("Brand proposal and current project identity differ")
    lock = document(read(root, ".identity/toolchain.lock.json"))
    if proposal["identity"]["selectedImplementation"] != lock["revision"]:
        raise ValueError("Brand proposal and immutable Identity pin differ")

    sources = document(read(root, ".identity/candidates/aurora/inventory.json"))
    declared = {row["id"]: row for row in sources["assets"]}
    if set(declared) != {"mark", "mark-small", "hero-master"}:
        raise ValueError("Selected artwork inventory changed without review")
    source_rows = []
    for row in proposal["artwork"]:
        actual = declared.get(row["id"])
        if actual is None or row["path"] != actual["path"] or row["sha256"] != actual["sha256"]:
            raise ValueError("Proposed artwork does not identify its retained source")
        payload = read(root, row["path"])
        if digest(payload) != row["sha256"] or len(payload) != row["bytes"]:
            raise ValueError("Selected artwork drift: " + row["path"])
        source_rows.append({"path": row["path"], "sha256": digest(payload), "bytes": len(payload)})
    if len(source_rows) != 3 or len({row["path"] for row in source_rows}) != 3:
        raise ValueError("Brand proposal must inventory each selected master once")

    manifest_bytes = read(root, MANIFEST)
    manifest = document(manifest_bytes)
    kit = module(root, "generate-aurora-kit")
    if (manifest.get("schema") != kit.SCHEMA or manifest.get("profile") != kit.PROFILE
            or manifest.get("identity_revision") != lock["revision"]):
        raise ValueError("Selected export manifest identity differs")
    if set(manifest["sources"]) != set(kit.INPUT_PATHS):
        raise ValueError("Selected export source inventory differs")
    inputs = {}
    for path, expected in manifest["sources"].items():
        actual = digest(read(root, path))
        if actual != expected:
            raise ValueError("Selected export source drift: " + path)
        inputs[path] = actual
    if digest(encoded(manifest["sources"])) != manifest["source_sha256"]:
        raise ValueError("Selected export aggregate source digest differs")

    outputs = {}
    output_rows = []
    for path, expected in manifest["outputs"].items():
        relative(path)
        payload = read(root, KIT + path)
        if digest(payload) != expected["sha256"] or len(payload) != expected["bytes"]:
            raise ValueError("Selected export drift: " + path)
        outputs[path] = payload
        output_rows.append({"path": KIT + path, "sha256": digest(payload), "bytes": len(payload)})
    existing = set()
    for path in (root / KIT).rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("Selected export tree has an unsafe node")
        if path.is_file():
            existing.add(path.relative_to(root / KIT).as_posix())
    if existing != set(outputs) | {"aurora-manifest.json", FULL_ZIP}:
        raise ValueError("Selected export tree differs from its inventory")
    if document(outputs["metadata/rights-and-sources.json"]) != sources:
        raise ValueError("Exported source and rights inventory differs")
    if outputs["metadata/hero-generation.json"] != read(root, ".identity/candidates/aurora/hero-generation.json"):
        raise ValueError("Exported hero generation record differs")
    hero = document(outputs["metadata/hero-generation.json"])
    if hero["artifact"]["sha256"] != declared["hero-master"]["sha256"]:
        raise ValueError("Generated hero does not match its retained provenance")
    members(read(root, KIT + FULL_ZIP), "deckystream-aurora-kit",
            {**outputs, "aurora-manifest.json": manifest_bytes})
    pngs = {PurePosixPath(path).name: payload for path, payload in outputs.items() if path.endswith(".png")}
    if len(pngs) != sum(path.endswith(".png") for path in outputs):
        raise ValueError("PNG preview names collide")
    members(outputs[PNG_ZIP], "deckystream-aurora-png", {**pngs, "START-HERE.txt": kit.PNG_PREVIEW_GUIDE})
    # Reconstruct geometry/text/metadata from source, rather than accepting a
    # coordinated rewrite of outputs, manifest and ZIP. Raster pixels remain
    # pinned inputs here; the separate exact Inkscape check recreates pixels.
    predictable = kit.render(root, raster=False)
    for path, payload in predictable.items():
        if path not in {kit.MANIFEST, FULL_ZIP, "index.html"} and outputs.get(path) != payload:
            raise ValueError("Selected source-to-export semantic drift: " + path)
    if outputs["index.html"] != kit.gallery(outputs):
        raise ValueError("Selected gallery differs from its pinned PNGs")

    notices = []
    for row in proposal["notices"]:
        payload = read(root, row["path"])
        if digest(payload) != row["sha256"]:
            raise ValueError("Retained license or attribution drift: " + row["path"])
        inputs[row["path"]] = digest(payload)
        notices.append({**row, "bytes": len(payload)})
    if outputs["licenses/DejaVu.txt"] != read(root, "branding/licenses/DejaVu.txt"):
        raise ValueError("Exported font notice differs")
    mirrors = {
        "site/assets/brand-icon.png": outputs["web/favicon-32.png"],
        "site/assets/brand-hero.png": outputs["github/readme-header.png"],
    }
    for path, expected in mirrors.items():
        if read(root, path) != expected:
            raise ValueError("Site brand projection drift: " + path)
        inputs[path] = digest(expected)
    ui = read(root, "steamdeck/decky/src/aurora-brand.mjs").decode()
    match = re.search(r"export const auroraSourceSHA256 = \"([a-f0-9]{64})\";", ui)
    from urllib.parse import unquote
    data_uri = re.search(r"export const auroraIcon = (\"[^\n]+\");", ui)
    if (match is None or match.group(1) != declared["mark-small"]["sha256"] or data_uri is None
            or unquote(json.loads(data_uri.group(1)).removeprefix("data:image/svg+xml,")).encode()
            != read(root, declared["mark-small"]["path"])):
        raise ValueError("Bundled compact mark differs from its retained source")
    readme = read(root, "README.md")
    if not all((KIT + path).encode() in readme for path in
               ("github/readme-header.png", "github/readme-header-light.png")):
        raise ValueError("README no longer references both selected headers")
    for path in (PROPOSAL, ".identity/governance/approvals.json",
                 ".identity/governance/provenance.json", "steamdeck/decky/src/aurora-brand.mjs",
                 "README.md", "scripts/review-branding.py"):
        inputs[path] = digest(read(root, path))
    if review_state == "accepted-owner-review":
        evidence = proposal["ownerApproval"]["evidence"]
        inputs[evidence] = digest(read(root, evidence))
    output_rows.extend({"path": KIT + path, "sha256": digest(read(root, KIT + path)),
                        "bytes": len(read(root, KIT + path))}
                       for path in ("aurora-manifest.json", FULL_ZIP))
    return {
        "schema": "deckystream.brand-review/v1", "outcome": "passed",
        "scope": "selected-source-export-and-review-proposal-consistency",
        "proposalStatus": review_state, "ownerApproval": proposal["ownerApproval"],
        "project": proposal["project"], "identityImplementation": lock["revision"],
        "sourceSHA256": digest(encoded(inputs)), "inputs": inputs,
        "artwork": source_rows, "artifacts": sorted(output_rows, key=lambda row: row["path"]),
        "notices": notices,
        "checks": ["selected-master-digests", "canonical-project-identity",
                   "manifest-source-and-output-digests", "both-archive-members-and-payloads",
                   "source-derived-vector-metadata-gallery-and-png-guide",
                   "retained-notices", "bundled-ui-and-site-projections", "readme-header-references"],
        "limits": ["This audit never grants rights, establishes human ownership or verifies a reviewer's authority.",
                   "Owner review of a proposal and production asset adoption are separate recorded actions.",
                   "Source-contract validation, exact raster reproduction, visual review and target/device qualification run separately.",
                   "No Identity compiler, released-contract conformance, publication or deployment is claimed."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=ROOT)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    try:
        result = audit(args.repository_root)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, RuntimeError) as error:
        parser.exit(1, "Brand review failed: " + str(error) + "\n")
    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"PASS: {len(result['artwork'])} selected masters, {len(result['artifacts'])} exports, "
              f"{len(result['notices'])} notices; {result['proposalStatus']}")
        print("Source SHA-256: " + result["sourceSHA256"])
        print("Byte consistency only; rights, production adoption and device approval are separate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

