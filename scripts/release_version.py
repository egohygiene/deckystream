"""Canonical product version and generated mirrors; no release or network calls.

VERSION has no leading v. A prerelease is the preview channel; a version without
prerelease identifiers is stable. Neither channel nor version proves publication.
"""
import importlib.util
import json
from pathlib import Path
import stat

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("version_release_reader", ROOT / "steamdeck/releases.py")
_READER = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_READER)
MIRRORS = ("steamdeck/decky/package.json", "steamdeck/decky/package-lock.json")


def validate_version(value):
    try:
        _READER.version_key(value)
    except _READER.ReleaseError as error:
        raise ValueError("Use the canonical SemVer without a leading v or build metadata") from error
    return value


def version_key(value):
    validate_version(value)
    return _READER.version_key(value)


def _read(path, limit=1024 * 1024):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Version inputs must not traverse linked paths")
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
        raise ValueError("Version input must be a bounded regular file")
    return path.read_bytes()


def read_version(root=ROOT):
    raw = _read(Path(root) / "VERSION", 128).decode("ascii")
    value = raw.removesuffix("\n")
    if raw not in (value, value + "\n") or value != value.strip():
        raise ValueError("VERSION must contain one plain SemVer line")
    return validate_version(value)


def describe(version):
    validate_version(version)
    return {"version": version, "tag": "v" + version,
            "channel": "preview" if _READER.version_key(version)[3] == 0 else "stable"}


def contract(root=ROOT):
    return describe(read_version(root))


def require_version(requested=None, root=ROOT):
    expected = read_version(root)
    if requested is not None and validate_version(requested) != expected:
        raise ValueError("Requested version differs from checked-out VERSION; prepare a reviewed version change first")
    return expected


def mirrored_bytes(root=ROOT, version=None):
    root = Path(root)
    version = read_version(root) if version is None else validate_version(version)
    result = {}
    for name in MIRRORS:
        data = json.loads(_read(root / name))
        if not isinstance(data, dict) or not isinstance(data.get("version"), str):
            raise ValueError("Version mirror has no root version: " + name)
        data["version"] = version
        if name.endswith("package-lock.json"):
            packages = data.get("packages")
            if not isinstance(packages, dict) or not isinstance(packages.get(""), dict):
                raise ValueError("Version lock mirror is missing its root package")
            packages[""]["version"] = version
        result[name] = (json.dumps(data, indent=2) + "\n").encode()
    return result


def check(root=ROOT):
    root = Path(root)
    expected = mirrored_bytes(root)
    for name, wanted in expected.items():
        if _read(root / name) != wanted:
            raise ValueError("Version mirror drift: " + name + "; run python3 scripts/release-version.py sync")
    return contract(root)


def sync(root=ROOT):
    root = Path(root)
    files = mirrored_bytes(root)
    # Read and validate every mirror before changing any of them. This updates
    # only root version fields; dependency entries and integrity data stay exact.
    for name, data in files.items():
        (root / name).write_bytes(data)
    return check(root)
