# algm-wikify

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
mkdir -p .claude/skills/algm-wikify
cp -r ~/.claude/skills/algm-wikify/* .claude/skills/algm-wikify/
git add .claude/skills/algm-wikify/
git commit -m "chore: add algm-wikify skill"
```

### Option B: User-level (personal install)

```bash
# Windows (Git Bash):
cp -r /path/to/algm-wikify ~/.claude/skills/algm-wikify

# macOS / Linux:
cp -r /path/to/algm-wikify ~/.claude/skills/algm-wikify
```

## Usage

### Initial setup (run once per repo)

```
/algm-wikify setup
```

This will:
1. Check that `graphify-out/GRAPH_REPORT.md` exists (run `/graphify` first if not)
2. Identify entities, flows, callgraphs, schemas, and pattern clusters to document,
   using a **three-tier coverage model** (see below) — not everything gets a page
3. Create `wiki/` directory structure, including `wiki/purpose.md` (the per-repo
   goal/audience/non-goals/judgment-call statement, written before any wiki page)
4. Write wiki pages using parallel agents — every page gets a `covers: [...]`
   frontmatter block listing the source files it cites
5. Update `AGENTS.md` or `CLAUDE.md` with the mandatory navigation protocol
6. Add `settings.json` hooks (SessionStart reminder + git-pull stale warning)
7. Commit everything on `feature/algm-wikify`

### Three-tier coverage model

Not every file earns a page — coverage cost scales with value:

| Tier | What qualifies | Output |
|---|---|---|
| **1 — Hubs** | God nodes from `GRAPH_REPORT.md`; top user-facing flows | Full entity / flow / callgraph / schema pages |
| **2 — Pattern clusters** | 3+ files sharing one architectural shape | One pattern page per cluster, backed by a verified live-extraction recipe instead of a hand-maintained per-file index |
| **3 — Long tail** | Everything else | No pages — `graphify-out/` covers structure; promote lazily if a real question surfaces reusable narrative |

Ambiguous cases (borderline hub, a cluster with only 2 confirmed members, etc.)
aren't silently skipped — they get a `considered-declined` entry in `wiki/log.md`
stating why, so a later session can tell "declined on purpose" from "nobody looked."

### After code changes

```
/algm-wikify update
```

Detects changed source files, finds affected wiki pages, updates claims, and logs the change.

### Weekly health check

```
/algm-wikify lint
```

Checks for: stale claims, orphan pages, broken cross-references, missing confidence markers,
HIGH claims without `file:line` citations.

## Wiki Structure

```
wiki/
  purpose.md         ← why this wiki exists, non-goals, the judgment-call rule — read first
  index.md           ← navigation entry point (updated on every change)
  log.md             ← append-only history of all wiki changes
  overview.md        ← system summary and main entry points
  execution-flows/   ← end-to-end feature flows (entry → response)
  entities/          ← major classes and modules (graphify god nodes)
  callgraphs/        ← function-by-function traces of complex functions
  schemas/           ← data invariants, storage layouts, state rules
  patterns/          ← one page per cluster of 3+ files sharing one shape
```

## Confidence Markers

Every factual claim in every wiki page has one of:

- `**[HIGH]**` — directly read in source, has `file:line` citation
- `**[MEDIUM]**` — logically inferred from code structure
- `**[LOW]**` — graphify inferred edge, not directly traced

This makes staleness detection automatic: if a cited file changes, any HIGH claim
that cites it needs re-verification.

## `covers:` Frontmatter

Every page opens with a small YAML block listing the source files it cites:

```markdown
---
covers: [file1.ext, file2.ext]
---
<!-- last_updated: YYYY-MM-DD | confidence: high|medium|mixed -->
```

This turns "which pages need review after I edit `file1.ext`" into a one-line
lookup instead of a full-wiki re-read:

```bash
grep -l "covers:.*file1.ext" wiki/**/*.md
```

`/algm-wikify update` and `/algm-wikify lint` both use `covers:` as their primary
source-of-truth for finding affected pages, falling back to full-text search
only for pages written before this convention existed.

## Team Workflow

1. **First team member** runs `/algm-wikify setup` → commits `wiki/` + updated CLAUDE.md + hooks
2. **All team members** pull → get wiki + hooks automatically
3. **After any significant code change** → run `/algm-wikify update`
4. **Weekly** → run `/algm-wikify lint` to catch drift

## Licence

CC BY 4.0 — see LICENSE file.
