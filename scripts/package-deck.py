#!/usr/bin/env python3
"""Build a reproducible Steam Deck archive and Decky ZIP from a source revision."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
from release_version import check as check_version, require_version
from decky_package import plugin_files, zip_payload

REPO = Path(__file__).resolve().parents[1]


def command(*args, **kwargs):
    return subprocess.check_output(args, cwd=REPO, text=True, **kwargs).strip()


def modules_json(data):
    decoder = json.JSONDecoder()
    while data.strip():
        value, end = decoder.raw_decode(data.lstrip())
        yield value
        data = data.lstrip()[end:]


def notices():
    text = "# Third-party notices\n\ndeckystream's CLI and application code retain the repository MIT license.\n\n"
    text += "OBS Studio and obs-gstreamer are separately installed GPL software from Flathub; their binaries are not included in this package.\n\n"
    text += "deckystream's independent capture implementation is MIT licensed. Its preferred source, native SDK header notices and full LGPL-2.1 text are included in CAPTURE-SOURCE.tar.gz and below. Separately installed GStreamer/GLib/PipeWire library binaries are not redistributed here.\n\n"
    text += (REPO / "steamdeck/capture/THIRD_PARTY_NOTICES.md").read_text() + "\n\n"
    text += "The Decky plugin imports @decky/api 1.1.3 as a separate, replaceable LGPL-2.1 module in dist/decky-api.js, with its license included. Its untouched package.json and src/ preferred source are in source/decky-api/SOURCE.tar.gz, with extraction/rebuild instructions alongside. Modifications change the manifest import to ./manifest.js and add the .js suffix to the types import for native browser modules. The original source is at https://github.com/SteamDeckHomebrew/loader-api. React and @decky/ui are supplied by Steam/Decky and are not bundled. Build inputs are pinned in steamdeck/decky/package-lock.json.\n\n"
    text += "## qrcode-generator 2.0.4\n\nLocal support QR generation uses the MIT-licensed qrcode-generator implementation. The pinned source package and lockfile identify the build input; the matching upstream license is also shipped as LICENSE.qrcode-generator.txt. No remote QR service receives a support address.\n\n"
    text += (REPO / "steamdeck/decky/LICENSE.qrcode-generator.txt").read_text() + "\n\n"
    text += "## Go standard library\n\n" + (Path(command("go", "env", "GOROOT")) / "LICENSE").read_text() + "\n"
    linked = {}
    for package in modules_json(command("go", "list", "-deps", "-json", ".")):
        module = package.get("Module")
        if module and not module.get("Main"):
            linked[module["Path"]] = module
    for _, module in sorted(linked.items()):
        directory = Path(module["Dir"])
        candidates = [directory / name for name in ["LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING"]]
        license_file = next((p for p in candidates if p.is_file()), None)
        if license_file is None:
            raise RuntimeError("Missing dependency license: " + module["Path"])
        text += "\n## " + module["Path"] + " " + module["Version"] + "\n\n" + license_file.read_text() + "\n"
    return text


def capture_source(epoch):
    output = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w") as archive:
            for name in sorted(["gstdeckystreamcapture.c", "Makefile", "README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "build.Dockerfile"]):
                data = (REPO / "steamdeck/capture" / name).read_bytes()
                info = tarfile.TarInfo("deckystream-Capture/" + name)
                info.size, info.mtime, info.mode = len(data), epoch, 0o644
                archive.addfile(info, io.BytesIO(data))
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="Assert the checked-out VERSION; defaults to that version")
    parser.add_argument("--revision", default=None)
    parser.add_argument("--allow-dirty", action="store_true", help="Local test packages only; manifest is marked dirty")
    args = parser.parse_args()
    args.version = require_version(args.version)
    check_version()
    if not args.version or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-" for c in args.version):
        raise SystemExit("Invalid version")
    revision = args.revision or command("git", "rev-parse", "HEAD")
    dirty = bool(command("git", "status", "--porcelain"))
    if dirty and not args.allow_dirty:
        raise SystemExit("Commit source changes first, or use --allow-dirty for a local test package")
    if revision != command("git", "rev-parse", "HEAD"):
        raise SystemExit("Package the checked-out revision; do not label different source with another SHA")
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise SystemExit("Use a full source commit SHA")
    epoch = int(command("git", "show", "-s", "--format=%ct", revision))
    if "go1.27.4" not in command("go", "version"):
        raise SystemExit("Use the pinned Go 1.27.4 toolchain")
    if command("node", "--version") != "v24.19.0" or command("npm", "--version") != "11.9.0":
        raise SystemExit("Use the pinned Node 24.19.0 and npm 11.9.0 tools")
    subprocess.run([sys.executable, str(REPO / "scripts/generate-product.py"), "--check"], check=True)
    subprocess.run([sys.executable, str(REPO / "scripts/generate-aurora-ui.py"), "--check"], check=True)
    subprocess.run(["node", str(REPO / "scripts/generate-support.mjs"), "--check"], check=True)
    for frontend_action in ("typecheck", "build"):
        subprocess.run([sys.executable, str(REPO / "scripts/frontend-command.py"), frontend_action], check=True)
    dist = REPO / "dist"
    dist.mkdir(exist_ok=True)
    subprocess.run([sys.executable, str(REPO / "scripts/build-deck-capture.py"), "--output", str(dist / "libgstdeckystreamcapture.so"), "--receipt", str(dist / "capture-build.json")], check=True)
    capture_library = (dist / "libgstdeckystreamcapture.so").read_bytes()
    capture_preferred_source = capture_source(epoch)
    binary = dist / "deckystream"
    env = dict(os.environ, CGO_ENABLED="0", GOOS="linux", GOARCH="amd64")
    subprocess.run(["go", "build", "-trimpath", "-buildvcs=false", "-ldflags", "-s -w -buildid= -X main.version=" + args.version + " -X main.commitSHA=" + revision, "-o", str(binary), "."], cwd=REPO, env=env, check=True)
    helper = dist / "decky-install"
    subprocess.run(["go", "build", "-trimpath", "-buildvcs=false", "-ldflags", "-s -w -buildid=", "-o", str(helper), "./cmd/deckystream-decky-install"], cwd=REPO, env=env, check=True)
    third_party = notices().encode()
    plugin = plugin_files(REPO, version=args.version, binary=binary.read_bytes(),
        capture_library=capture_library, frontend=REPO / "steamdeck/decky/dist",
        capture_source=capture_preferred_source, notices=third_party,
        revision=revision, dirty=dirty, capture_receipt=(dist / "capture-build.json").read_bytes())
    plugin_zip = zip_payload(plugin, epoch)
    (dist / "deckystream-decky.zip").write_bytes(plugin_zip)
    files = {name: (REPO / "steamdeck" / name).read_bytes() for name in ["setup.py", "bridge.py", "setup.html", "setup.js", "setup.css", "uninstall.py", "install.py", "installer_ui.py", "Install deckystream.desktop", "decky.py", "update.py", "releases.py", "Update deckystream.desktop", "Update deckystream.sh", "paths.py", "product.py", "Uninstall deckystream.desktop"]}
    files.update({"deckystream": binary.read_bytes(), "decky-install": helper.read_bytes(), "LICENSE": (REPO / "LICENSE").read_bytes(), "THIRD_PARTY_NOTICES.md": third_party, "STEAM-DECK.md": (REPO / "docs/steam-deck.md").read_bytes(), "deckystream-decky.zip": plugin_zip, "libgstdeckystreamcapture.so": capture_library, "CAPTURE-SOURCE.tar.gz": capture_preferred_source})
    manifest = {"version": args.version, "updater_version": args.version, "revision": revision, "dirty": dirty, "go": "go1.27.4", "node": "24.19.0", "npm": "11.9.0", "platform": "linux/amd64", "files": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    files["manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    files["install.py"] = (REPO / "steamdeck/install.py").read_bytes()
    files["Install deckystream.desktop"] = (REPO / "steamdeck/Install deckystream.desktop").read_bytes()
    archive_path = dist / ("deckystream-deck_" + args.version + "_linux_amd64.tar.gz")
    with archive_path.open("wb") as output:
        with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w") as archive:
                for name, data in sorted(files.items()):
                    info = tarfile.TarInfo("deckystream-" + args.version + "/" + name)
                    info.size = len(data)
                    info.mtime = epoch
                    info.mode = 0o755 if name in {"deckystream", "decky-install", "install.py", "Install deckystream.desktop", "Update deckystream.desktop", "Update deckystream.sh", "Uninstall deckystream.desktop"} else 0o644
                    archive.addfile(info, io.BytesIO(data))
    (dist / "manifest.json").write_bytes(files["manifest.json"])
    artifacts = [archive_path, dist / "deckystream-decky.zip", dist / "manifest.json"]
    checksums = "".join(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name + "\n" for path in artifacts)
    (dist / "SHA256SUMS").write_text(checksums)
    print(checksums)


if __name__ == "__main__":
    main()
