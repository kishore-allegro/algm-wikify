#!/usr/bin/env python
"""Generate wiki/.source-map.json from wiki page file:line citations."""
import re
import json
import sys
from pathlib import Path

# Matches `path/to/file.py:NNN` or `path/to/file.py:NNN-MMM` (line ranges included)
CITATION_RE = re.compile(
    r'`([a-zA-Z0-9_/.-]+\.(?:py|ts|js|go|java|rb|rs|cs|cpp|c|h|kt)):\d+(?:-\d+)?`'
)


def build_source_map(root: Path) -> dict:
    """Scan wiki/ pages for file:line citations. Returns {basename: [wiki_page_paths]}."""
    wiki_dir = root / "wiki"
    if not wiki_dir.exists():
        return {}
    source_map: dict = {}
    for md_file in wiki_dir.rglob("*.md"):
        if md_file.name.startswith("."):
            continue
        content = md_file.read_text(encoding="utf-8")
        rel_page = str(md_file.relative_to(root)).replace("\\", "/")
        for match in CITATION_RE.finditer(content):
            basename = Path(match.group(1)).name
            if basename not in source_map:
                source_map[basename] = []
            if rel_page not in source_map[basename]:
                source_map[basename].append(rel_page)
    return source_map


def write_source_map(source_map: dict, root: Path) -> None:
    out = root / "wiki" / ".source-map.json"
    out.write_text(json.dumps(source_map, indent=2), encoding="utf-8")


def main():
    root = Path.cwd()
    source_map = build_source_map(root)
    write_source_map(source_map, root)
    print(f"Source map: {len(source_map)} files mapped")


if __name__ == "__main__":
    main()
