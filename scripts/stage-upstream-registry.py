#!/usr/bin/env python3
"""Stage only the published, validated registry data from one upstream commit."""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

# Match the app's maximum registry response size, and bound the entire copy.
MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
SOURCE_URL = "https://github.com/MetrolistGroup/faraday"
CONFIG_FILES = {"player_configs.json", "player-registry.json"}
RELEASE_FILE = re.compile(r"releases/[a-f0-9]{8}\.json")


def git(repository, *args):
    return subprocess.check_output(["git", "-C", str(repository), *args])


def stage(repository, destination, previous_registry):
    commit = git(repository, "rev-parse", "HEAD^{commit}").decode().strip()
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("Invalid source commit")
    entries = git(repository, "ls-tree", "-r", "-l", "-z", commit, "--", "registry")
    destination.mkdir()
    total = 0
    names = set()
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, blob, raw_size = metadata.decode("ascii").split()
        path = raw_path.decode("ascii")
        name = path.removeprefix("registry/")
        if (
            not path.startswith("registry/")
            or (name not in CONFIG_FILES and not RELEASE_FILE.fullmatch(name))
            or mode != "100644"
            or kind != "blob"
        ):
            raise ValueError(f"Unexpected registry entry: {path}")
        size = int(raw_size)
        total += size
        if size > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
            raise ValueError("Registry exceeds size limits")
        data = git(repository, "cat-file", "blob", blob)
        if len(data) != size:
            raise ValueError(f"Incorrect size for {path}")
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        names.add(name)

    if not CONFIG_FILES.issubset(names):
        raise ValueError("Missing registry or config table")
    registry = json.loads((destination / "player-registry.json").read_bytes())
    previous = json.loads(previous_registry.read_bytes())
    if (
        datetime.datetime.fromisoformat(registry["updatedAt"])
        < datetime.datetime.fromisoformat(previous["updatedAt"])
    ):
        raise ValueError("Source registry is older than the current fork registry")
    players = registry["players"]
    if not players or any(
        p["status"] != "validated" or not re.fullmatch(r"[a-f0-9]{8}", p["playerHash"])
        for p in players
    ):
        raise ValueError("Registry contains an unvalidated or invalid player")
    releases = {f"releases/{p['playerHash']}.json" for p in players}
    if names != CONFIG_FILES | releases:
        raise ValueError("Release files do not match the registry")

    (destination / "upstream-source.json").write_text(
        json.dumps({"repository": SOURCE_URL, "commit": commit}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Staged {len(players)} validated player records from {commit}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(
            "Usage: stage-upstream-registry.py SOURCE_REPO DESTINATION EXISTING_REGISTRY"
        )
    stage(*(Path(arg) for arg in sys.argv[1:]))
