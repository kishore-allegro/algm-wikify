---
name: algm-wikify
description: >
  Set up or maintain a graph + wiki knowledge layer for any codebase. Use when the
  user says "/algm-wikify", "/algm-wikify setup", "set up the wiki", "document this
  codebase for AI assistants", "add knowledge graph and wiki", "algm wikify", or
  "wikify". Also triggers on "/algm-wikify update" (incremental maintenance after code
  changes) and "/algm-wikify lint" (health check for stale claims and broken links).
---

# algm-wikify

**Created by Allegro AI Team**

Built on Andrej Karpathy's LLM Wiki concept. Turns any codebase into a persistent,
three-layer knowledge system: graphify builds the structural graph, this skill builds
the wiki (execution flows, entities, schemas), and CLAUDE.md/AGENTS.md enforces the
navigation protocol so future sessions never cold-read source files from scratch.

**Licence:** CC BY 4.0. You are free to share and adapt this skill for any purpose,
provided you give appropriate credit to the original author.

**Feedback & Support:** Route methodology feedback to your team's internal issue tracker.
If feedback is about a bug in this skill's instructions, acknowledge it and correct your
execution. If it's about the methodology itself, log it as a team improvement.

---

## What This Builds

Three knowledge layers, lowest to highest:

```
Raw sources (code)
      ↓
graphify-out/    ← structural map: nodes, edges, communities, god nodes
      ↓
wiki/            ← THIS SKILL: execution flows, entity docs, callgraphs, schemas
      ↓
CLAUDE.md        ← schema layer: nav protocol enforcing graph→wiki→code order
```

**Result:** Any team member (or future Claude session) can navigate a complex codebase
without re-reading it from scratch. Break-even vs. build cost: ~8 sessions (~3 working days).

---

## Savings

- **60–70% fewer input tokens** per exploration/debugging task
- **3–8 minutes per session** eliminated (cold-reading time)
- **Lower hallucination rate** — every HIGH claim has a file:line citation that can be verified

---

## Mid-Session Checkpoint

If this repo has both `graphify-out/` and `wiki/`, and you find yourself past ~100 raw Read/Grep/Bash calls in the current session without having checked `wiki/index.md` or run a `graphify query`, or you've re-read the same file more than twice, stop and check the knowledge layer before continuing to explore manually — a long raw-exploration session in a wikified repo is a signal the layer isn't being consulted, not that it's insufficient.

## Brief Verification (applies to Step 4 dispatch)

If you are asked to write or update wiki pages from a **pre-compiled knowledge brief** (e.g. a summary handed to you by the user or another agent) instead of doing your own Step 4 source reads, treat every claim in that brief as unverified — [MEDIUM] at best — until you've independently checked it against the actual source file. Briefs have been found to contain material errors (wrong return types, wrong field names, wrong tuple arity) at a rate high enough that transcribing them verbatim into [HIGH]-confidence wiki claims is not safe. This doesn't apply to Step 4 itself, which already requires agents to read source directly — it applies when that step is bypassed.

## Invocation Modes

| Command | When to use |
|---|---|
| `/algm-wikify` or `/algm-wikify setup` | New repo — full setup: graph check → targets → wiki pages → nav protocol → hooks → commit |
| `/algm-wikify update` | After code changes — incremental: find changed files → update affected pages → log |
| `/algm-wikify lint` | Weekly — health check: stale claims, orphan pages, broken links, missing markers |

---

## SETUP MODE

### Before Starting: Prerequisite Check

1. Check that `graphify-out/GRAPH_REPORT.md` exists:
   ```bash
   ls graphify-out/GRAPH_REPORT.md
   ```
   If it does not exist: **STOP**. Tell the user:
   > "Run `/graphify` first to build the knowledge graph, then re-invoke `/algm-wikify setup`."
   Do not proceed without the graph.

2. Confirm the repo has git history:
   ```bash
   git log --oneline -1
   ```
   If not a git repo, proceed anyway (skip the commit step at the end).

---

### Step 1 — Read the Graphify Report

```bash
cat graphify-out/GRAPH_REPORT.md
```

Extract from the output:
- **God nodes / high-degree nodes**: these become entity wiki pages
- **Top communities**: these inform `overview.md`
- **Main entry point file**: execution-flow starting point

If GRAPH_REPORT.md is sparse or missing detail, also read:
```bash
cat README.md
```

Full target-selection guide: read `references/what-to-document.md` in this skill directory.

---

### Step 2 — Identify Documentation Targets

Produce a target list (show it to the user, then proceed):

- **Tier 1 (Hubs)**: God nodes from GRAPH_REPORT.md + top user-facing flows.
  Full entity / execution-flow / callgraph / schema pages.
- **Tier 2 (Pattern clusters)**: 3+ files sharing one architectural shape.
  One pattern page per cluster. Detect via community membership, naming convention,
  or shared base type.
- **Tier 3 (Long tail)**: Everything else — no pages; `graphify-out/` covers structure.

For anything that doesn't cleanly fall into one tier (borderline hub, cluster with only
2 confirmed members, etc.), do not silently pick a tier — apply the **third-bucket rule**
in `references/what-to-document.md` and record the "considered, declined" reasoning in
`wiki/log.md` at Step 5.

Full selection logic: `references/what-to-document.md` in this skill directory.

---

### Step 3 — Create Branch + Wiki Directory

```bash
git checkout -b feature/algm-wikify
mkdir -p wiki/execution-flows wiki/entities wiki/callgraphs wiki/schemas wiki/patterns
```

Create starter files now (before agents run):

**`wiki/log.md`:**
```markdown
# Wiki Log
<!-- Append-only. Format: ## [YYYY-MM-DD] action | page | notes -->

## [TODAY] initial-build | all pages | Wiki created from graphify report + source analysis.
```

**`wiki/overview.md`:**
Write a 1-2 paragraph system summary from README.md and the graphify community list.
Include: what the system does, main components, key entry points.

**`wiki/purpose.md`** — write this BEFORE any wiki page, using the template below. Every
agent dispatched in Step 4, and every future session doing `update`/`lint`, should read
this file first — it's the judgment-call anchor that survives across sessions even when
this conversation's context doesn't:
```markdown
# Wiki Purpose
<!-- last_updated: TODAY -->

**Goal:** Document how [REPO NAME] executes end-to-end so future agent sessions don't
cold-read source from scratch.

**Audience:** AI coding agents, not human onboarding docs — optimize for grep-ability
and `file:line` precision over prose readability.

**Non-goals:** Not an exhaustive API reference. Not a replacement for `graphify-out/`
(structural facts belong there). Not a place for speculative documentation of code
nobody has asked about yet.

**The judgment-call rule:** When deciding whether something earns a wiki page, ask:
"does documenting this reduce a future session's cold-read cost by more than it costs
to keep accurate?" If genuinely unsure, don't add it — log the consideration in
`wiki/log.md` as `considered-declined` instead of silently picking either way (see the
third-bucket rule in `references/what-to-document.md`).

**Scope for this repo:** [paste the Tier 1/2/3 target list from Step 2 here]
```

**`wiki/index.md`** — use the starter template below, filling in TODAY and REPO NAME:
```markdown
# [REPO NAME] Wiki Index
<!-- last_updated: TODAY | confidence: mixed -->

This wiki documents **how [REPO NAME] executes end-to-end** — function call chains
with `file:line` references and confidence levels. Complements `graphify-out/` (structural
graph). Use: check index → read relevant page → open specific source files if needed.

**[HIGH]** = directly read in source, has `file:line` | **[MEDIUM]** = logically inferred | **[LOW]** = graphify edge

## Overview
- [Purpose](purpose.md) — why this wiki exists, what it's not for, the judgment-call rule
- [System Overview](overview.md) — what this system does and main entry points

## Execution Flows
_(links added as pages are written)_

## Entities
_(links added as pages are written)_

## Call Graphs
_(links added as pages are written)_

## Schemas
_(links added as pages are written)_

## Patterns
_(links added as pages are written)_
```

---

### Step 4 — Write Wiki Pages (Parallel Agents)

**Dispatch 4 agents IN A SINGLE MESSAGE** (they must run in parallel, not sequentially).

Model tiers: Sonnet for pages requiring complex multi-file inference; Haiku for templated
content where accuracy requirements are lower and field documentation is the primary task.

Every agent below must give each page it writes a `covers: [...]` YAML frontmatter block
listing every source file the page cites — see `references/page-templates.md`'s frontmatter
convention. This is what makes "which pages need review after I edit this file" a `grep`,
not a re-read of the whole wiki.

**Agent A — Tier 1 entity pages (model: Sonnet):**
> "Read the source files for the following entities in this repo: [LIST ENTITY FILES from graphify god nodes]. For each entity, write a wiki page to `wiki/entities/[EntityName].md`. Use the entity template from `[SKILL_DIR]/references/page-templates.md`, including its `covers: [...]` frontmatter block listing every file this page cites. Every factual claim must have a **[HIGH]**, **[MEDIUM]**, or **[LOW]** confidence marker. Every **[HIGH]** claim must cite `file.py:line`. Use relative links (e.g. `../execution-flows/foo.md`) for cross-references. Use Sonnet — these pages require HIGH confidence claims with file:line citations and complex multi-file inference. After writing all pages, return a list of page filenames written."

**Agent B — Execution-flow pages (model: Sonnet):**
> "Read the main entry point and trace the following execution flows for this repo: [LIST FLOWS from README.md]. Write pages to `wiki/execution-flows/[flow-name].md`. Use the execution-flow template from `[SKILL_DIR]/references/page-templates.md`, including its `covers: [...]` frontmatter block listing every file this page cites. Trace each flow function-by-function — entry point → each major step → output. Cite `file.py:line` for every step. Mark every claim with a confidence marker. Use Sonnet — flows require multi-file tracing and accuracy is critical. Return a list of page filenames written."

**Agent C — Callgraph pages (Sonnet) + Schema pages (Haiku):**
> "For callgraphs of these high-degree functions: [LIST from graphify high-degree nodes] — write to `wiki/callgraphs/[name].md` using Sonnet (deep function tracing required, file:line citations for every call). For schema/domain-model pages: [LIST from state files] — write to `wiki/schemas/[name].md` using Haiku (templated field documentation, cheaper tier sufficient). Use templates from `[SKILL_DIR]/references/page-templates.md`, including each page's `covers: [...]` frontmatter block. Mark every claim with confidence markers. Return a list of pages written."

**Agent D — Pattern pages (model: Haiku, Tier 2 clusters only):**
> "For each Tier-2 pattern cluster identified in Step 2: (1) construct a shell command
> that extracts a live per-file summary from each member file's own self-describing
> metadata (docstrings, decorator args, description/name fields, OpenAPI summaries —
> whatever is idiomatic to this codebase); (2) RUN that command and confirm it returns
> non-empty output for every member file; (3) write `wiki/patterns/[PatternName].md`
> using the pattern page template from `[SKILL_DIR]/references/page-templates.md`,
> including its `covers: [...]` frontmatter block — list every member file the cluster
> contains, not just the ones you happened to cite inline, since this page stands in for
> all of them. Use Haiku — pattern pages are templated by design, Haiku quality is sufficient.
> If the recipe returns empty or errors for any member file, omit the Recipe section
> and add a note explaining why. Return a list of pages written."

Replace `[SKILL_DIR]` with the actual path to this skill (e.g. `~/.claude/skills/algm-wikify` or `.claude/skills/algm-wikify`).

Wait for all agents to complete before Step 5.

---

### Step 5 — Update index.md

For every page written by the agents, add a link + one-line summary to `wiki/index.md` under the correct section header. Every page must be reachable from index.md — this is the navigation contract.

---

### Step 6 — Update AGENTS.md or CLAUDE.md

Check which file exists:
```bash
ls AGENTS.md CLAUDE.md 2>/dev/null
```

- If `AGENTS.md` exists → append the nav protocol to it (BEFORE any existing content)
- If `CLAUDE.md` exists → append the nav protocol to it
- If neither → create `CLAUDE.md`

**Read the exact text to paste from `references/nav-protocol.md` in this skill directory.**
It contains two sections: the mandatory navigation protocol and the LLM Wiki maintenance guide.
Place the nav protocol section FIRST, before any other content in the file.

---

### Step 7 — Add settings.json Hooks

Read the current settings:
```bash
cat .claude/settings.json 2>/dev/null || echo "{}"
```

**Read `references/settings-hooks.md` in this skill directory** for the exact JSON to merge.
Merge all four hooks (SessionStart, PreToolUse/Read, PostToolUse/Read, PostToolUse/Bash) into
the existing settings.json, preserving all existing content. Do not overwrite existing hooks —
merge into the arrays. All hook commands use repo-relative paths (`python .claude/hooks/...`).

Validate after merging:
```bash
jq . .claude/settings.json
```

Fix any JSON syntax errors before proceeding.

---

### Step 8 — Build Source Map + Install git Hooks

After wiki pages and settings.json are in place:

```bash
python .claude/hooks/build-source-map.py
```

Verify `wiki/.source-map.json` exists and has at least one entry per entity page written.
If it is empty, check that wiki pages contain `` `filename.py:NNN` `` citations — the source
map builds from those patterns.

Add `.gitignore` entry and commit:
```bash
echo "wiki/.session-reads.tmp" >> .gitignore
git add .gitignore wiki/.source-map.json .claude/hooks/
git commit -m "feat: add wiki hooks and source map"
```

Tell the user:
> "Run `bash .claude/hooks/setup.sh` to install git hooks on your machine (copies pre-push
> and post-merge hooks to `.git/hooks/`). Share this command with teammates after they clone
> the repo."

---

### Step 8 — Commit

```bash
git add wiki/ AGENTS.md .claude/settings.json   # adjust: CLAUDE.md if that's what was updated
git commit -m "feat: add LLM wiki layer with graph-first navigation protocol"
```

Tell the user:
> "Wiki setup complete. [N] pages written across [entities/flows/callgraphs/schemas]. Run `/algm-wikify lint` to verify."

---

## UPDATE MODE

Run when invoked as `/algm-wikify update` or after the user mentions code changes.

### Step 1 — Find Changed Source Files
```bash
git diff HEAD~1 --name-only
```
For uncommitted changes:
```bash
git status --short
```

### Step 2 — Find Affected Wiki Pages
For each changed source file, check its `covers:` frontmatter first — this is exact,
not a prose-substring guess:
```bash
grep -l "covers:.*changed_filename.py" wiki/**/*.md
```
Fall back to a full-text search for pages written before the frontmatter convention:
```bash
grep -r "changed_filename.py" wiki/ -l
```

### Step 3 — Update Affected Pages
For each affected page:
1. Re-read the changed source file at the lines the wiki page cites
2. Update any claims that are now wrong — change the text AND update `file.py:line` if moved
3. For claims you can't verify without a deep re-read: add a stale warning:
   ```markdown
   > ⚠️ **Possible stale info** — source file changed [DATE]; this claim needs re-verification.
   ```
4. Update the `<!-- last_updated: YYYY-MM-DD -->` header comment to today's date

### Step 4 — Log the Update
Append to `wiki/log.md`:
```
## [YYYY-MM-DD] update | [page-name] | [what changed and why]
```

---

## LINT MODE

Run when invoked as `/algm-wikify lint`. Execute all 5 checks and report findings as a table.

### Check 1: Stale Claims
Prefer each page's `covers:` frontmatter as the source-of-truth file list (mechanical,
no regex guessing). Fall back to scraping `file:line` citations only for pages written
before the frontmatter convention existed:
```bash
# Primary: read covers: frontmatter per page
for f in $(find wiki -name '*.md'); do
  covers=$(sed -n '/^covers:/p' "$f" | sed 's/covers: *\[//;s/\]//')
  [ -n "$covers" ] && echo "$f: $covers"
done

# Fallback for pages with no covers: frontmatter — scrape inline citations
grep -roh '`[a-z_/]*\.py:[0-9]*`' wiki/ | sed 's/:[0-9]*`//' | tr -d '`' | sort -u
```
For each file found:
```bash
git log -1 --format="%ci" -- <cited-file>
```
Compare against the page's `<!-- last_updated -->` date. Flag pages where source is newer.

### Check 1a: Missing `covers:` Frontmatter
```bash
grep -rL '^covers:' wiki/execution-flows/ wiki/entities/ wiki/callgraphs/ wiki/schemas/ wiki/patterns/ 2>/dev/null
```
Any page returned predates the frontmatter convention or was written without it — add
the block (list every file the page cites with a `file:line` citation).

### Check 1b: Pattern Page Staleness

For each page in `wiki/patterns/`:

**Recipe still runs:**
```bash
# Extract the Recipe command from between the ```bash fence and the > Verified line,
# then run it and check for non-empty output.
recipe=$(sed -n '/^## Recipe/,/^## /p' "$page" | sed -n '/^```bash/,/^```/p' | grep -v '^```')
if [ -z "$recipe" ]; then
  echo "NO_RECIPE: $page"
elif ! output=$(eval "$recipe" 2>/dev/null) || [ -z "$output" ]; then
  echo "RECIPE_FAILED: $page"
fi
```

**Member files still exist:**
```bash
grep -oP '(?<=- `)[^`]+' wiki/patterns/*.md | while IFS=: read page member; do
  [ -f "$member" ] || echo "MISSING_MEMBER: $page → $member"
done
```

A failing Recipe or missing member file means the pattern page is stale — flag it with
a suggested fix (re-run recipe and update, or update the Members list).

### Check 2: Missing Confidence Markers
```bash
grep -rL '\*\*\[HIGH\]\*\*\|\*\*\[MEDIUM\]\*\*\|\*\*\[LOW\]\*\*' wiki/
```
Files returned contain no confidence markers — flag them all.

### Check 3: Orphan Pages
```bash
find wiki/ -name "*.md" | while read f; do
  name=$(basename "$f" .md)
  grep -rl "$name" wiki/ --include="*.md" | grep -v "$f" > /dev/null || echo "ORPHAN: $f"
done
```

### Check 4: Broken Cross-References
Find all relative links in wiki pages and check they resolve:
```bash
grep -roh '\]\(\.\./[^)]*\)' wiki/ | sed 's/.*(//' | sed 's/)//' | while read link; do
  [ -f "wiki/$link" ] || [ -f "$link" ] || echo "BROKEN: $link"
done
```

### Check 5: HIGH Without file:line
```bash
grep -rn '\*\*\[HIGH\]\*\*' wiki/ | grep -v '[a-z_/]*\.py:[0-9]'
```
Flag any HIGH claim missing a `file.py:line` citation.

**Report format** (table):
| Page | Check | Issue | Suggested fix |
|---|---|---|---|
| execution-flows/auth.md | Stale | auth.py changed 2026-07-08, wiki last updated 2026-07-01 | Re-read auth.py lines cited on this page |

Fix or annotate each finding before closing the lint run.

---

## Confidence Markers

Every factual claim in every wiki page must have exactly one marker:

```
**[HIGH]**   — you read this directly in source code and can cite file.py:line.
               MANDATORY: must be followed by a `file.py:line` citation.
               Example: `auth.py:142` — `validate_token()` checks...

**[MEDIUM]** — you inferred this logically from surrounding code structure.
               No file:line required, but note the basis for inference.
               Example: Inferred from error handling pattern in adjacent functions.

**[LOW]**    — graphify INFERRED edge; you have not traced this in source.
               Use sparingly; prefer MEDIUM for logical inferences.
```

**Enforcement rules:**
- Cannot write HIGH without a `file.py:line` reference — no exceptions
- Page-level `<!-- confidence: -->` = lowest confidence marker on that page
- When uncertain between HIGH and MEDIUM: choose MEDIUM — safer than hallucinating precision
- Claims you cannot support: write as `> TODO-VERIFY: [claim]` blockquote, not as assertion
- Every claim that is not obvious setup/context gets a marker

---

## Page Format Summary

All pages: markdown with a small YAML frontmatter block for `covers:`, relative links only.

Every page starts with:
```
---
covers: [file1.ext, file2.ext]
---
<!-- last_updated: YYYY-MM-DD | confidence: high|medium|mixed -->
```
`covers:` lists every source file the page cites — it's what makes "which pages does
editing this file affect" a `grep -l 'covers:.*filename'` instead of a full-wiki re-read.
List every file with a `file:line` citation on the page; omit files only mentioned in
prose without a citation.

**Full templates with real examples** are in `references/page-templates.md` in this skill directory.
Read that file before writing any wiki pages or directing subagents to write them.

Quick summary of the 4 page types:
- **Execution-flow**: entry point → numbered execution chain (file:line + function + purpose per step) → key invariants → see also
- **Entity**: definition + file:line → method groups → role in system → see also
- **Callgraph**: signature + file:line → function-by-function trace (setup, main logic, branches, return) → see also
- **Schema**: rules with code examples → which code consumes each rule → see also

---

## Pre-Flight Checklist

Before declaring setup complete, verify all of the following:

- [ ] `wiki/purpose.md` exists and states goal, audience, non-goals, and the judgment-call rule
- [ ] `wiki/index.md` links to every page written, with a one-line summary per page
- [ ] `wiki/log.md` has a dated entry for initial build
- [ ] Every wiki page has a `covers: [...]` frontmatter block listing its cited source files
- [ ] Every wiki page has a `<!-- last_updated: YYYY-MM-DD | confidence: ... -->` header
- [ ] Every ambiguous Step 2 target has a `considered-declined` entry in `wiki/log.md`, not a silent skip
- [ ] Every factual claim has a confidence marker (**[HIGH]**, **[MEDIUM]**, or **[LOW]**)
- [ ] Every `**[HIGH]**` claim has a `file.py:line` citation immediately after it
- [ ] All relative links (`../entities/Name.md`) resolve to actual files
- [ ] AGENTS.md or CLAUDE.md has the nav protocol placed BEFORE any other content
- [ ] `.claude/settings.json` has both hooks (SessionStart + PostToolUse)
- [ ] `jq . .claude/settings.json` exits 0 (valid JSON)
- [ ] `git log --oneline -1` shows the wiki commit on `feature/algm-wikify`

If any check fails: fix it before telling the user setup is complete.

---

## Team Sharing

### Option A: Project-level (recommended)
Check the skill into the AI tool repo — every team member who pulls gets it:
```bash
mkdir -p .claude/skills/algm-wikify
cp -r ~/.claude/skills/algm-wikify/* .claude/skills/algm-wikify/
git add .claude/skills/algm-wikify/
git commit -m "chore: add algm-wikify skill for team"
```

### Option B: User-level (individual install)
```bash
# Windows (Git Bash):
cp -r /path/to/algm-wikify ~/.claude/skills/algm-wikify
```

### CLAUDE.md snippet (paste in each project after setup)
After running setup, add this to the project's CLAUDE.md as a permanent reminder:
```markdown
## Codebase Navigation

This repo has a graphify knowledge graph (`graphify-out/`) and LLM wiki (`wiki/`).
Protocol: graph first → wiki second → code last. Start at `wiki/index.md`.
Run `/algm-wikify update` after code changes. Run `/algm-wikify lint` weekly.
```
