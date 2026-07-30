# What to Document: Target Selection Guide

Use this to decide which entities, flows, callgraphs, and schemas to document
when setting up the wiki. The goal is high-value coverage, not exhaustive coverage —
the wiki is for *execution flows and behavioral synthesis*, not a graph dump.

Read `wiki/purpose.md` first if it exists — it states this repo's specific goal,
audience, non-goals, and judgment-call rule. This guide is the general method; `purpose.md`
is the per-repo instance of it.

---

## Reading GRAPH_REPORT.md

Open `graphify-out/GRAPH_REPORT.md`. Find these sections:

### God Nodes / High-Degree Nodes
Look for a section listing nodes by edge count (in-degree + out-degree combined).
These are the entities that "know about" the most things in the codebase.

```
# God Nodes (top nodes by edge count)
SessionManager      — 107 edges
PromptProcessor     — 89 edges
CommandDispatcher   — 74 edges
GemsService         — 65 edges
```

**Decision:** Any node with >15 edges is worth an entity page.
Top 5-8 nodes = your entity page list.

### Community Names
Look for a community detection section listing cluster names.
These tell you what logical subsystems exist.

```
Community 1: Auth / User Management (12 nodes)
Community 2: File Handling + Uploads (18 nodes)
Community 3: LLM Generation Pipeline (24 nodes)
```

Use community names to write `wiki/overview.md` and to group entity pages.

### Entry Points
Look for nodes with high in-degree but low out-degree — these are consumers, not producers.
Or look for nodes explicitly labeled as entry points / main / app / router.

---

## Three-Tier Coverage Model

| Tier | What qualifies | Output |
|---|---|---|
| **Tier 1 — Hubs** | God nodes from GRAPH_REPORT.md; top user-facing flows | Full entity / execution-flow / callgraph / schema pages |
| **Tier 2 — Pattern clusters** | 3+ files sharing one repeated architectural shape | One pattern page per cluster |
| **Tier 3 — Long tail** | Everything else | No pages — use `graphify-out/` for structure |

---

## Tier 1: Hubs (Full Pages)

These earn the hand-writing cost because they are structurally central and every future
session will need to reason about them. Write entity, execution-flow, callgraph, and schema
pages exactly as the current templates specify.

### Identifying Tier 1 nodes from GRAPH_REPORT.md

If `graphify-out/GRAPH_REPORT.md` has a "God Nodes" section, every node listed there is Tier 1.

If the section is absent or sparse, compute the cutoff yourself:
1. Collect all nodes and their edge counts from the graphify JSON output
2. Sort descending by edge count
3. Take the top 10-15% — that's your Tier 1 entity list

Secondary signals that bump a node into Tier 1 regardless of edge count:
- Appears in >3 execution flows
- Shared singleton / core service (XxxService, XxxManager, SessionManager)
- Router or dispatcher called by most entry points

### Identifying Tier 1 execution flows

- Every user-facing feature that crosses >3 files
- Named in README as a key capability
- Main entry-point branches (each major `if`/`elif` is often its own flow)
- Async / background pipelines

### Identifying Tier 1 callgraphs and schemas

Callgraphs: functions >50 lines, >5 outgoing calls, or the "heart" of a key Tier 1 flow.

Schemas: state shared across >3 files, paired data structures that must stay in sync,
storage-path conventions (GCS, Firestore, DB), invariants that cause silent bugs if violated.

### Tier 1 initial page limits

Start with 5-8 entity pages, 3-5 flow pages, 2-3 callgraphs, 2-3 schemas. Add incrementally.
A wiki with 12 accurate pages is far more useful than 50 pages where 30 are stale.

---

## Tier 2: Pattern Clusters (One Pattern Page per Cluster)

A pattern cluster is a group of ≥3 files that share one repeated architectural shape. The hand-
writing cost here is low because you write ONE page for the whole cluster, not one per file.
The value is the narrative "why" that grep cannot produce.

### Detecting clusters (try in order, stop when you find ≥1 cluster)

**Step A — graphify community membership:**
Open `graphify-out/GRAPH_REPORT.md` and look for community clusters. A community where ≥3
members share a naming pattern (same prefix/suffix or base type) is a candidate cluster.

**Step B — naming convention scan:**
```bash
ls path/to/dir/ | grep -E '(Handler|Repository|Controller|Service|Adapter|Provider)\.(py|ts|cs|go)$'
```
If ≥3 files match the same suffix, you have a cluster.

**Step C — shared base type:**
```bash
grep -rl "class.*\(BaseName\)\|class.*extends BaseName\|@BaseName" src/
```
If ≥3 files inherit from / implement the same base, you have a cluster.

Each detected cluster becomes one pattern page in `wiki/patterns/`. Do not generate
speculative clusters — only document clusters where the shared shape is genuinely non-obvious
from the filenames alone.

### Recipe requirement

Before writing the pattern page, you MUST construct and run a shell command that extracts
a live per-file summary from each member's own self-describing metadata. Acceptable sources:
- Python docstrings: `python3 -c "import ast, pathlib; ..."` or `grep -A1 '"""'`
- Decorator arguments: `grep -h "@some_decorator" files...`
- Description/name fields: `grep -h "description\s*=" files...`
- OpenAPI summary fields: `grep -h '"summary"' files...`

The command must return non-empty, human-readable output for every member file. If it
returns empty or errors on any file, fix the command or omit the Recipe section (with a note).
Never write a placeholder recipe that hasn't been run.

---

## Tier 3: Long Tail (No Pages)

Everything that isn't Tier 1 or Tier 2 gets no wiki page upfront. Use `graphify-out/` for
structure questions about these files — it's free, auto-generated, and never stale.

**Lazy promotion:** If a future session reads a Tier-3 file to answer a real question and
finds genuinely non-obvious, reusable narrative, promote it then: either create a Tier-1
page (if it turns out to be more central than the initial graph suggested) or extend an
existing Tier-2 pattern page. Never promote speculatively before a real question arises.

---

## The Third-Bucket Rule: Never Silently Skip an Ambiguous Case

Every target you evaluate ends up in one of three buckets: **document it**, **skip it**,
or — the one that's easy to lose — **considered it seriously and declined, for a reason
worth recording**. Don't collapse that third bucket into a silent skip. The difference
matters to a future session: silence is indistinguishable from "nobody looked at this,"
while a recorded decline means "someone already made this call, here's why, revisit only
if the premise changes."

**When a case is ambiguous enough to trigger this rule:**
- A node's edge count is close to the Tier 1 cutoff but you decided not to write a page
- A candidate pattern cluster has fewer than 3 confirmed members, or members share a name
  suffix but not an actual contract
- A file looks like it should have self-describing metadata for a Recipe, but the metadata
  turns out to be inconsistent or absent for some members
- Someone (a teammate, a prior session, an issue) explicitly asked whether X should be
  documented, and you decided no

**What to do:** log it in `wiki/log.md` with the `considered-declined` action (see
`page-templates.md`'s Log Entry Format), stating what was considered and why it didn't
qualify. This costs one line and prevents two failure modes: a later session re-doing the
same investigation from scratch, and a later session wrongly assuming a gap in coverage
means the wiki is incomplete rather than deliberate.

Do not use this rule to justify writing a page for something that doesn't meet the bar —
"I thought about it and logged it" is not a substitute for actually meeting the Tier 1/2
threshold. It's specifically for recording a **decision to not** write a page, so that
decision is visible instead of indistinguishable from an oversight.

---

## What NOT to Document

Avoid creating wiki pages for:
- **Simple utility functions** (< 10 lines, 1-2 callers) — not worth the maintenance
- **Pure data holders** without logic — document their schema instead
- **External library wrappers** that are just pass-through — the library has its own docs
- **Every function** — the wiki is synthesis, not a complete function index (graphify has that)
- **Obvious code** — if a function's name makes its behavior completely clear, skip it

