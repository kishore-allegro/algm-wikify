#!/usr/bin/env python
"""Verify Allegro gateway credentials. Exits 0 always — used as a warning, not a gate."""
import sys
import os

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    base_url = os.environ.get("ANTHROPIC_BASE_URL", "")

    if not api_key or not base_url:
        print("⚠️  Allegro gateway credentials not set.")
        print("   Set these in your shell profile (~/.bashrc or ~/.zshrc):")
        print("     export ANTHROPIC_BASE_URL=https://llm.allegromicro.ai")
        print("     export ANTHROPIC_API_KEY=<your key from my.allegromicro.ai>")
        print("   Wiki auto-update will be skipped until credentials are set.")
        sys.exit(0)

    try:
        import anthropic
        client = anthropic.Anthropic(base_url=base_url, api_key=api_key)
        client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1,
            messages=[{"role": "user", "content": "ping"}],
        )
        print("✅ Allegro gateway: connected.")
    except Exception as e:
        print(f"⚠️  Allegro gateway check failed: {e}")
        print("   Wiki auto-update will be skipped until credentials work.")
    sys.exit(0)


if __name__ == "__main__":
    main()
