#!/usr/bin/env python
"""Write wiki/.stale when pushing without credentials."""
import json
import subprocess
import sys
from pathlib import Path
from datetime import date


def main():
    source_map_path = Path("wiki/.source-map.json")
    if not source_map_path.exists():
        sys.exit(0)

    source_map = json.loads(source_map_path.read_text(encoding="utf-8"))

    result = subprocess.run(
        ["git", "diff", "--name-only", "origin/HEAD...HEAD"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        result = subprocess.run(
            ["git", "diff", "HEAD~1", "--name-only"],
            capture_output=True, text=True,
        )

    changed = [f for f in result.stdout.strip().splitlines() if f]
    stale_files = [f for f in changed if Path(f).name in source_map]

    if not stale_files:
        sys.exit(0)

    stale = {
        "files": stale_files,
        "stale_since": date.today().isoformat(),
        "pushed_by": "no-credentials",
    }
    Path("wiki/.stale").write_text(json.dumps(stale, indent=2), encoding="utf-8")
    subprocess.run(["git", "add", "wiki/.stale"])
    subprocess.run([
        "git", "commit", "--no-verify", "-m",
        f"chore: mark wiki stale -- {len(stale_files)} file(s) need update",
    ])
    print(f"   Marked {len(stale_files)} file(s) stale in wiki/.stale")


if __name__ == "__main__":
    main()
