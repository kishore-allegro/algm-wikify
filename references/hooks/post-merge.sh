#!/bin/bash
# Installed to .git/hooks/post-merge by setup.sh

if [ ! -f "wiki/.stale" ]; then
    exit 0
fi

if [ -z "$ANTHROPIC_API_KEY" ] || [ -z "$ANTHROPIC_BASE_URL" ]; then
    exit 0
fi

echo "📋 Stale wiki pages detected -- resolving..."
python .claude/hooks/auto-update-wiki.py --from-stale
