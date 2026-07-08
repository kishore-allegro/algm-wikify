# llm-wiki

A Claude Code skill that builds and maintains a **graph + wiki knowledge layer** on top of
any codebase. Eliminates cold-reading of source files in every session by building a
persistent, structured knowledge base that Claude can query instead.

Built on Andrej Karpathy's LLM Wiki concept.

## What problem does this solve?

Every time Claude starts a new session in a large codebase, it re-derives the same
knowledge from scratch: reading files, grepping for functions, tracing call chains.
This wastes 3-8 minutes per session and 10,000-40,000 input tokens — before any
actual work starts.

This skill builds a three-layer knowledge system:

```
Raw source code
      ↓
graphify-out/    ← structural graph: nodes, edges, god nodes, communities
      ↓
wiki/            ← THIS SKILL: execution flows, entities, callgraphs, schemas
      ↓
CLAUDE.md        ← enforcement: graph→wiki→code navigation protocol
```

Once built, every session starts at the wiki — not at the source code.

## Savings (measured on real repos)

- **60-70% fewer input tokens** per exploration/debugging task
- **3-8 minutes per session** eliminated
- **Lower hallucination rate** — every HIGH claim has a `file:line` citation

Break-even vs. build cost: ~8 sessions (~3 working days of normal use).

## Prerequisites

1. graphify must be installed and run first:
   ```
   /graphify
   ```
   This builds `graphify-out/GRAPH_REPORT.md`, which the wiki setup reads to identify
   what to document.

2. Claude Code with access to this skill.

## Install

### Option A: Project-level (recommended for teams)

Check the skill into your AI tool repo — every team member who pulls gets it automatically:

```bash
mkdir -p .claude/skills/llm-wiki
cp -r ~/.claude/skills/llm-wiki/* .claude/skills/llm-wiki/
git add .claude/skills/llm-wiki/
git commit -m "chore: add llm-wiki skill"
```

### Option B: User-level (personal install)

```bash
# Windows (Git Bash):
cp -r /path/to/llm-wiki ~/.claude/skills/llm-wiki

# macOS / Linux:
cp -r /path/to/llm-wiki ~/.claude/skills/llm-wiki
```

## Usage

### Initial setup (run once per repo)

```
/llm-wiki setup
```

This will:
1. Check that `graphify-out/GRAPH_REPORT.md` exists (run `/graphify` first if not)
2. Identify entities, flows, callgraphs, and schemas to document
3. Create `wiki/` directory structure
4. Write wiki pages using parallel agents
5. Update `AGENTS.md` or `CLAUDE.md` with the mandatory navigation protocol
6. Add `settings.json` hooks (SessionStart reminder + git-pull stale warning)
7. Commit everything on `feature/llm-wiki`

### After code changes

```
/llm-wiki update
```

Detects changed source files, finds affected wiki pages, updates claims, and logs the change.

### Weekly health check

```
/llm-wiki lint
```

Checks for: stale claims, orphan pages, broken cross-references, missing confidence markers,
HIGH claims without `file:line` citations.

## Wiki Structure

```
wiki/
  index.md              ← navigation entry point (updated on every change)
  log.md                ← append-only history of all wiki changes
  overview.md           ← system summary and main entry points
  execution-flows/      ← end-to-end feature flows (entry → response)
  entities/             ← major classes and modules (graphify god nodes)
  callgraphs/           ← function-by-function traces of complex functions
  schemas/              ← data invariants, storage layouts, state rules
```

## Confidence Markers

Every factual claim in every wiki page has one of:

- `**[HIGH]**` — directly read in source, has `file:line` citation
- `**[MEDIUM]**` — logically inferred from code structure
- `**[LOW]**` — graphify inferred edge, not directly traced

This makes staleness detection automatic: if a cited file changes, any HIGH claim
that cites it needs re-verification.

## Team Workflow

1. **First team member** runs `/llm-wiki setup` → commits `wiki/` + updated CLAUDE.md + hooks
2. **All team members** pull → get wiki + hooks automatically
3. **After any significant code change** → run `/llm-wiki update`
4. **Weekly** → run `/llm-wiki lint` to catch drift

## Licence

CC BY 4.0 — see LICENSE file.
