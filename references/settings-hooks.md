# Settings Hooks

Four hooks to add to `.claude/settings.json`. Read the existing file first, then
MERGE these hooks into it — never overwrite existing content.

All hook commands use **repo-relative paths** (`python .claude/hooks/...`) so they work
on any developer machine with Python in PATH.

---

## How to Merge

1. Read existing `.claude/settings.json`:
   ```bash
   cat .claude/settings.json 2>/dev/null || echo "{}"
   ```

2. Add or merge the `hooks` key. If `hooks` already exists, add into the existing
   arrays rather than replacing them. If a hook event type array already
   exists with other hooks, append to them.

3. Validate after merging:
   ```bash
   jq . .claude/settings.json
   ```

---

## Hook 1: SessionStart — Wiki Injection

Fires at session start. Injects `wiki/index.md` into the model's context and clears
the session-reads tracker. Also clears old echo-based navigation reminders if present.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/session-start.py"
          }
        ]
      }
    ]
  }
}
```

---

## Hook 2: PreToolUse/Read — Source-File Interceptor

Fires before every Read tool call. Blocks reads of wiki-covered source files until
the corresponding wiki page has been read in this session.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Read",
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/pre-read-intercept.py"
          }
        ]
      }
    ]
  }
}
```

---

## Hook 3: PostToolUse/Read — Metric Logger + Session Reads Tracker

Fires after every Read tool call. Records wiki page reads in `.session-reads.tmp`
(unblocks future interceptor checks) and logs `covered_read` events to the metrics log.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Read",
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/post-read-log.py"
          }
        ]
      }
    ]
  }
}
```

---

## Hook 4: PostToolUse/Bash — Stale Wiki Warning

Fires after any Bash command that pulls new code. Reminds the model to check
whether the wiki needs updating after a git pull/merge/fetch.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.command' 2>/dev/null | grep -qE '^git (pull|merge|fetch)' && echo '{\"hookSpecificOutput\":{\"hookEventName\":\"PostToolUse\",\"additionalContext\":\"Git pull/merge/fetch detected. The LLM wiki may now be stale. Run /algm-wikify update to refresh any pages whose source files changed. Check wiki/log.md for recent update history.\"}}' || true"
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
            "command": "python .claude/hooks/session-start.py"
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Read",
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/pre-read-intercept.py"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Read",
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/post-read-log.py"
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.command' 2>/dev/null | grep -qE '^git (pull|merge|fetch)' && echo '{\"hookSpecificOutput\":{\"hookEventName\":\"PostToolUse\",\"additionalContext\":\"Git pull/merge/fetch detected. The LLM wiki may now be stale. Run /algm-wikify update to refresh any pages whose source files changed. Check wiki/log.md for recent update history.\"}}' || true"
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
merge carefully — append to existing arrays, never replace. Always preserve existing hooks.
