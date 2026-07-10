#!/bin/bash
# Run once after cloning a repo with algm-wikify to install hooks.
# Usage: bash .claude/hooks/setup.sh

set -e

echo "🔧 algm-wikify setup"

# Verify gateway (warns if missing, does not block)
python .claude/hooks/verify-gateway.py

# Build source map
python .claude/hooks/build-source-map.py

# Install git hooks
cp .claude/hooks/pre-push.sh .git/hooks/pre-push && chmod +x .git/hooks/pre-push
cp .claude/hooks/post-merge.sh .git/hooks/post-merge && chmod +x .git/hooks/post-merge

# Ensure session-reads is gitignored
if ! grep -qF "wiki/.session-reads.tmp" .gitignore 2>/dev/null; then
    echo "wiki/.session-reads.tmp" >> .gitignore
    git add .gitignore 2>/dev/null && git commit --no-verify -m "chore: gitignore wiki session-reads tmp" 2>/dev/null || true
fi

echo "✅ Hooks installed: pre-push, post-merge"
echo "   Run /algm-wikify lint to check wiki health."
