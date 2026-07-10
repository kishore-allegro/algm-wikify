#!/bin/bash
# Installed to .git/hooks/pre-push by setup.sh

set -e

if [ -z "$ANTHROPIC_API_KEY" ] || [ -z "$ANTHROPIC_BASE_URL" ]; then
    echo "⚠️  Wiki auto-update skipped: Allegro gateway credentials not set."
    echo "   Get your key at: https://my.allegromicro.ai"
    echo "   Push allowed. Wiki marked stale — resolved by next credentialed push."
    python .claude/hooks/build-stale-marker.py 2>/dev/null || true
    exit 0
fi

echo "🔍 Updating wiki..."
python .claude/hooks/auto-update-wiki.py

echo "🔍 Updating knowledge graph (incremental)..."
if command -v graphify >/dev/null 2>&1; then
    graphify . --update 2>/dev/null && \
        git add graphify-out/ 2>/dev/null && \
        { git diff --cached --quiet graphify-out/ || \
          git commit --no-verify -m "chore: update graph (incremental)" 2>/dev/null; } || true
else
    echo "   graphify not in PATH, skipping graph update."
fi

exit 0
