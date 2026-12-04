#!/usr/bin/env python3
"""Show, check or synchronize the version contract. Never publish or tag."""
import argparse
import json
from pathlib import Path
import sys

import release_version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("show", "check", "sync"))
    parser.add_argument("--repository-root", type=Path, default=release_version.ROOT)
    parser.add_argument("--format", choices=("json", "value", "env"), default="json")
    args = parser.parse_args()
    try:
        action = {"show": release_version.contract, "check": release_version.check,
                  "sync": release_version.sync}[args.action]
        result = action(args.repository_root)
        if args.format == "value":
            print(result["version"])
        elif args.format == "env":
            # SemVer validation excludes whitespace, shell syntax and newlines.
            print("DECKYSTREAM_VERSION=" + result["version"])
            print("DECKYSTREAM_BUILD_VERSION=" + result["version"])
            print("DECKYSTREAM_TAG=" + result["tag"])
            print("DECKYSTREAM_CHANNEL=" + result["channel"])
            print("DECKYSTREAM_RUNTIME=dist/deckystream-deck_" + result["version"] + "_linux_amd64.tar.gz")
        else:
            print(json.dumps(result, sort_keys=True))
        return 0
    except (ValueError, OSError, UnicodeError, KeyError, TypeError) as error:
        print("Version contract refused: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
