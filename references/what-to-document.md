# What to Document: Target Selection Guide

Use this to decide which entities, flows, callgraphs, and schemas to document
when setting up the wiki. The goal is high-value coverage, not exhaustive coverage —
the wiki is for *execution flows and behavioral synthesis*, not a graph dump.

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

## Entity Page Thresholds

| Signal | Threshold | Create entity page? |
|---|---|---|
| Graphify edge count | >15 edges | Yes |
| Graphify edge count | 8-15 edges | Maybe (judge by role) |
| Graphify edge count | <8 edges | No (unless critical path) |
| God node designation | Any | Yes |
| Appears in >3 execution flows | Any | Yes |
| Shared service / singleton | Any | Yes |

**Limit:** 5-8 entity pages for the initial wiki build. You can add more incrementally.

**Common entity types to look for:**
- Session/context managers
- Core service classes (XxxService, XxxManager)
- Domain model classes (called from many places)
- Routers / dispatchers
- AI/LLM adapter wrappers

---

## Execution-Flow Page Thresholds

| Signal | Threshold | Create flow page? |
|---|---|---|
| User-facing feature crossing >3 files | Any | Yes |
| Named in README as a key capability | Any | Yes |
| Called from main entry point | Any | Yes |
| Complex conditional routing | Any | Yes |
| Async / background pipeline | Any | Yes |

**How to identify flows:**
1. Read `README.md` — every bullet in "What it does" is a candidate flow
2. Read the main entry point file — every major `if`/`elif` branch is often a flow
3. Ask: "What does a user/caller do to trigger this?" — that's the flow

**Examples from real repos:**
- `user-message-to-ai-response.md` — the main E2E flow
- `gem-publish-lifecycle.md` — draft → pending → published state transitions
- `file-upload-flow.md` — POST /files/upload → background task → GCS

**Limit:** 3-5 flow pages for the initial wiki build. Add more as needed.

---

## Callgraph Page Thresholds

| Signal | Threshold | Create callgraph page? |
|---|---|---|
| Function >50 lines | Any | Yes |
| Function with >5 outgoing calls | Any | Yes |
| Function that is the "heart" of a key flow | Any | Yes |
| God node's primary method | Any | Yes |

**How to identify callgraph candidates:**
1. Look for god nodes' most-called methods in graphify
2. Look for functions that appear in multiple execution flows
3. Ask: "If I had to understand one function to understand this system, which one?"

**Examples from real repos:**
- `path_classifier_injector.md` — 150+ lines, 8+ function calls, heart of routing
- `gems-router.md` — 21 endpoints, all pointing to service methods
- `retrieval-pipeline.md` — the complex file selection + context assembly chain

**Limit:** 2-3 callgraph pages for the initial wiki build.

---

## Schema Page Thresholds

| Signal | Threshold | Create schema page? |
|---|---|---|
| State shared across >3 files | Any | Yes |
| Paired data structures (must stay in sync) | Any | Yes |
| Storage path conventions (GCS, Firestore, DB) | Any | Yes |
| Data invariants that cause silent bugs if violated | Any | Yes |
| API request/response models used everywhere | Any | Yes |

**How to identify schemas:**
1. Look for shared dictionaries, session state, or context objects
2. Look for storage path constants (bucket paths, Firestore collection names)
3. Look for domain models (Pydantic BaseModel, dataclasses) used across many files
4. Ask: "What invariants are easy to accidentally break?"

**Examples from real repos:**
- `session-state-invariants.md` — paired arrays that must stay synchronized
- `gcs-firestore-schema.md` — storage paths for gems, files, subscriptions
- `domain-models.md` — all Pydantic models with field descriptions

**Limit:** 2-3 schema pages for the initial wiki build.

---

## What NOT to Document

Avoid creating wiki pages for:
- **Simple utility functions** (< 10 lines, 1-2 callers) — not worth the maintenance
- **Pure data holders** without logic — document their schema instead
- **External library wrappers** that are just pass-through — the library has its own docs
- **Every function** — the wiki is synthesis, not a complete function index (graphify has that)
- **Obvious code** — if a function's name makes its behavior completely clear, skip it

---

## Coverage Targets (Initial Build)

For a medium codebase (2,000-10,000 lines, 10-30 key files):

| Type | Initial target | Max |
|---|---|---|
| Entity pages | 5-8 | 15 |
| Execution-flow pages | 3-5 | 10 |
| Callgraph pages | 2-3 | 8 |
| Schema pages | 2-3 | 6 |
| **Total** | **12-19** | **39** |

Start smaller and add pages incrementally as sessions reveal gaps. A wiki with 12
accurate pages is far more useful than 50 pages where 30 are stale or wrong.
