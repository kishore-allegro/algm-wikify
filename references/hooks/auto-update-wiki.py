#!/usr/bin/env python
"""Update stale wiki pages via Claude Haiku. Called by pre-push and post-merge git hooks."""
import sys
import json
import os
import subprocess
from pathlib import Path
from datetime import date

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

HAIKU_MODEL = "claude-haiku-4-5-20251001"


def get_client():
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    base_url = os.environ.get("ANTHROPIC_BASE_URL", "")
    if not api_key or not base_url:
        return None
    import anthropic
    return anthropic.Anthropic(base_url=base_url, api_key=api_key)


def get_stale_data():
    stale_path = Path("wiki/.stale")
    if not stale_path.exists():
        return None
    return json.loads(stale_path.read_text(encoding="utf-8"))


def get_changed_files():
    result = subprocess.run(
        ["git", "diff", "--name-only", "origin/HEAD...HEAD"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        result = subprocess.run(
            ["git", "diff", "HEAD~1", "--name-only"],
            capture_output=True, text=True,
        )
    return [f for f in result.stdout.strip().splitlines() if f]


def update_wiki_page(client, wiki_page: str, source_file: str) -> str:
    wiki_content = Path(wiki_page).read_text(encoding="utf-8")
    source_content = Path(source_file).read_text(encoding="utf-8")
    today = date.today().isoformat()
    response = client.messages.create(
        model=HAIKU_MODEL,
        max_tokens=8192,
        messages=[{"role": "user", "content": (
            f"Update this wiki page to reflect changes in the source file.\n\n"
            f"Source file ({source_file}):\n{source_content}\n\n"
            f"Current wiki page:\n{wiki_content}\n\n"
            f"Instructions:\n"
            f"- Update only claims that changed in the source file\n"
            f"- Keep the same markdown structure and format\n"
            f"- Update the <!-- last_updated: --> date to {today}\n"
            f"- Maintain all confidence markers ([HIGH], [MEDIUM], [LOW])\n"
            f"- Update file:line citations if line numbers changed\n"
            f"- Return ONLY the updated wiki page content, no explanation"
        )}],
    )
    updated = response.content[0].text
    Path(wiki_page).write_text(updated, encoding="utf-8")
    return updated


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    from_stale = "--from-stale" in argv

    client = get_client()
    if not client:
        sys.exit(0)

    source_map_path = Path("wiki/.source-map.json")
    if not source_map_path.exists():
        sys.exit(0)
    source_map = json.loads(source_map_path.read_text(encoding="utf-8"))

    if from_stale:
        stale_data = get_stale_data()
        if not stale_data:
            sys.exit(0)
        files = stale_data.get("files", [])
        stale_since = stale_data.get("stale_since", "unknown")
    else:
        stale_data = None
        stale_since = None
        files = get_changed_files()

    stale_pages: dict = {}
    for f in files:
        basename = Path(f).name
        for wiki_page in source_map.get(basename, []):
            if Path(wiki_page).exists() and Path(f).exists():
                stale_pages[wiki_page] = f

    if not stale_pages:
        sys.exit(0)

    updated = []
    for wiki_page, source_file in stale_pages.items():
        try:
            update_wiki_page(client, wiki_page, source_file)
            updated.append(wiki_page)
            print(f"✅ Updated: {wiki_page}")
        except Exception as e:
            print(f"⚠️  Failed to update {wiki_page}: {e}", file=sys.stderr)

    if not updated:
        sys.exit(0)

    subprocess.run(["python", ".claude/hooks/build-source-map.py"], check=False)

    if from_stale and stale_data:
        Path("wiki/.stale").unlink(missing_ok=True)
        subprocess.run(["git", "add", "wiki/", "-A"], check=False)
        subprocess.run(
            ["git", "commit", "--no-verify", "-m",
             f"chore: resolve stale wiki from {stale_since}"],
            check=False,
        )
    else:
        source_names = ", ".join(sorted({Path(v).name for v in stale_pages.values()}))
        subprocess.run(["git", "add", "wiki/", "-A"], check=False)
        subprocess.run(
            ["git", "commit", "--no-verify", "-m",
             f"chore: auto-update wiki for {source_names}"],
            check=False,
        )

    sys.exit(0)


if __name__ == "__main__":
    main()
