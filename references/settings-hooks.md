# Settings Hooks

Two hooks to add to `.claude/settings.json`. Read the existing file first, then
MERGE these hooks into it — never overwrite existing content.

---

## How to Merge

1. Read existing `.claude/settings.json`:
   ```bash
   cat .claude/settings.json 2>/dev/null || echo "{}"
   ```

2. Add or merge the `hooks` key. If `hooks` already exists, add into the existing
   arrays rather than replacing them. If `SessionStart` or `PostToolUse` arrays already
   exist with other hooks, append to them.

3. Validate after merging:
   ```bash
   jq . .claude/settings.json
   ```

---

## Hook 1: SessionStart — Navigation Protocol Reminder

Fires at the start of every session. Injects the graph→wiki→code reminder into
the model's context so it's visible at session start without requiring CLAUDE.md re-read.

**JSON to merge into `.claude/settings.json`:**

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo '{\"hookSpecificOutput\":{\"hookEventName\":\"SessionStart\",\"additionalContext\":\"MANDATORY NAVIGATION PROTOCOL: (1) GRAPH FIRST — run graphify query from repo root. (2) WIKI SECOND — check wiki/index.md for relevant page. (3) CODE LAST — only then open specific source files. This applies to all work: debugging, features, code review, refactoring. The graph and wiki exist to prevent re-deriving knowledge every session.\"}}'"
          }
        ]
      }
    ]
  }
}
```

---

## Hook 2: PostToolUse (Bash) — Stale Wiki Warning

Fires after any Bash command that pulls new code. Reminds the model to check
whether the wiki needs updating after a git pull/merge/fetch.

**JSON to merge into `.claude/settings.json`:**

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.command' 2>/dev/null | grep -qE '^git (pull|merge|fetch)' && echo '{\"hookSpecificOutput\":{\"hookEventName\":\"PostToolUse\",\"additionalContext\":\"Git pull/merge/fetch detected. The LLM wiki may now be stale. Run /llm-wiki update to refresh any pages whose source files changed. Check wiki/log.md for recent update history.\"}}' || true"
          }
        ]
      }
    ]
  }
}
```

---

## Full Combined Example

If `.claude/settings.json` is empty or doesn't exist yet, use this as the full file:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo '{\"hookSpecificOutput\":{\"hookEventName\":\"SessionStart\",\"additionalContext\":\"MANDATORY NAVIGATION PROTOCOL: (1) GRAPH FIRST — run graphify query from repo root. (2) WIKI SECOND — check wiki/index.md for relevant page. (3) CODE LAST — only then open specific source files. This applies to all work: debugging, features, code review, refactoring. The graph and wiki exist to prevent re-deriving knowledge every session.\"}}'"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.command' 2>/dev/null | grep -qE '^git (pull|merge|fetch)' && echo '{\"hookSpecificOutput\":{\"hookEventName\":\"PostToolUse\",\"additionalContext\":\"Git pull/merge/fetch detected. The LLM wiki may now be stale. Run /llm-wiki update to refresh any pages whose source files changed. Check wiki/log.md for recent update history.\"}}' || true"
          }
        ]
      }
    ]
  }
}
```

---

## Merging with Existing Hooks

If `.claude/settings.json` already has hooks (e.g. from graphify or other tools),
merge carefully. Example of existing + new:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "existing-hook-command-here"   // ← keep existing
          },
          {
            "type": "command",
            "command": "echo '{\"hookSpecificOutput\":{...}}'\"  // ← add new
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "existing-bash-hook-here"     // ← keep existing
          },
          {
            "type": "command",
            "command": "jq -r '.tool_input.command' ..."  // ← add new
          }
        ]
      }
    ]
  }
}
```

Always preserve existing hooks. The `hooks` key uses arrays — append, don't replace.
