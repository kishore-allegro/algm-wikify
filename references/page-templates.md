# Page Templates

Complete templates for the five wiki page types. Use these when writing wiki pages or
directing subagents to write them. Every template opens with a small YAML frontmatter
block listing `covers:` — the source files the page cites — followed by the existing
`<!-- last_updated | confidence -->` comment. `covers:` is what makes "which pages does
editing this file affect" a `grep -l 'covers:.*filename'` instead of a full-wiki re-read;
list every file that has a `file:line` citation on the page, not files only mentioned
in prose.

---

## Template 1: Execution-Flow Page

Use for: end-to-end feature flows (user action → system response).

```markdown
---
covers: [file1.py, file2.py, file3.py]
---
# Flow: [Feature Name]
<!-- last_updated: YYYY-MM-DD | confidence: high|medium|mixed -->

Brief one-sentence description of what this flow does and when it triggers.

## Entry Point
**File**: `path/file.py:line` — `function_name()` — what triggers this flow and how

## Execution Chain

### 1. [Step Name] **[HIGH]**
`file.py:line` — `function_name(args)` → brief description of what it does
  → calls `other_file.py:line` — `sub_function()` — why/what

### 2. [Step Name] **[HIGH]**
`file.py:line` — `ClassName.method()` → what it does
  → returns `(type, shape)` consumed by step 3

### 3. [Step Name] **[MEDIUM]**
Inferred from: [reason — e.g. error handling pattern, naming convention, adjacent code]
`file.py` — `SomeClass.method()` — what it likely does based on inference

### 4. [Step Name] **[LOW]**
graphify INFERRED edge from [SourceNode] → [TargetNode]. Not directly traced in source.
Likely: `file.py` — `function()` — inferred purpose

## Key Invariants
- [State rule that must hold throughout this flow] **[HIGH]** — `file.py:line` enforces this
- [Precondition that must be true at entry] **[MEDIUM]**

## Error Cases
- [Condition] → raises `ExceptionType` **[HIGH]** — `file.py:line`
- [Condition] → falls back to [alternative path] **[MEDIUM]**

## See Also
- [RelatedEntity](../entities/RelatedEntity.md) — provides state in step 2
- [AnotherFlow](another-flow.md) — called from step 3 in the X case
- [SchemaName](../schemas/schema.md) — invariants that apply in step 4
```

### Real example excerpt (from algm-bigal):

```markdown
---
covers: [main.py, adapters/streamlit/session.py, st_components/st_PATH_prompt_classifier.py, core/prompt_processor.py]
---
# Flow: User Message → AI Response
<!-- last_updated: 2026-07-06 | confidence: mixed -->

Full pipeline from user pressing Enter to the AI response appearing in the chat UI.

## Entry Point
**File**: `main.py:1847` — `handle_user_message()` — called by Streamlit on Enter key press

## Execution Chain

### 1. Session State Read **[HIGH]**
`main.py:1847` — `handle_user_message()` → reads current session from `st.session_state`
  → calls `adapters/streamlit/session.py:23` — `get_session_state()` — returns typed wrapper

### 2. PATH Classification **[HIGH]**
`main.py:1855` — `path_classifier_injector()` → determines routing category (GEM/TOOL/CHAT/RESEARCH)
  → calls `st_components/st_PATH_prompt_classifier.py:45` — `PATH_classify()` — Gemini flash call

### 3. Prompt Augmentation **[HIGH]**
`core/prompt_processor.py:89` — `PromptProcessor.augment()` → adds todos, files, gem context
  → calls `_augment_with_gem_files()` at line 234 if PATH = GEM

## See Also
- [SessionManager](../entities/SessionManager.md) — provides session state in step 1
- [PATH Classification](path-classification.md) — full detail on step 2
```

---

## Template 2: Entity Page

Use for: major classes, services, or modules (typically god nodes in graphify).

```markdown
---
covers: [path/file.py]
---
# [EntityName]
<!-- last_updated: YYYY-MM-DD | confidence: high|medium|mixed -->

One-sentence description of what this entity is and its primary responsibility.

## Definition **[HIGH]**
**File**: `path/file.py:line` — `class EntityName` or `module entity_name`
Brief note on instantiation / lifecycle (singleton? per-request? per-session?).

## Method Groups

### [Group 1 Name] (e.g. "File Management")
**[HIGH]** — `file.py:line-range`
- `method_a(args)` — what it does
- `method_b(args)` — what it does, key side effect

### [Group 2 Name] (e.g. "Auth / Access Control")
**[MEDIUM]** — inferred from method signatures
- `check_permission(user, resource)` — likely validates department access
- `get_user_context()` — likely returns UserContext domain object

### [Group 3 Name]
**[LOW]** — graphify edge only; not traced
- `some_method()` — graphify shows this connects to [OtherEntity]

## Key Attributes / State
**[HIGH]** — `file.py:line`
- `self.attribute_name: Type` — what it stores and why

## Role in the System **[MEDIUM]**
How this entity connects to the rest of the codebase: who creates it, who calls it,
what flows depend on it.

## See Also
- [RelatedEntity](RelatedEntity.md) — called from method_a
- [RelevantFlow](../execution-flows/flow.md) — the primary flow that uses this entity
- [SchemaName](../schemas/schema.md) — data shapes this entity works with
```

### Real example excerpt (from algm-bigal):

```markdown
---
covers: [adapters/streamlit/session.py]
---
# SessionManager
<!-- last_updated: 2026-07-06 | confidence: high -->

Central state hub for a single BigAl user session — typed getter/setter wrapper around
Streamlit's flat `st.session_state` dict.

## Definition **[HIGH]**
**File**: `adapters/streamlit/session.py:23` — `class SessionManager`
Instantiated once per page render via `get_session_state()`. Not a singleton — a new
wrapper is created each time but wraps the same persistent `st.session_state` store.

## Method Groups

### User & Auth Info **[HIGH]** — `session.py:30-85`
- `get_user()` → returns current `UserContext` (name, email, department)
- `get_user_email()` → string shortcut
- `is_admin()` → bool from Firestore user record

### File Management **[HIGH]** — `session.py:120-195`
- `add_file(name, content, mask)` → appends to BOTH `session_text_file_names` and `session_text_mask_array` (invariant: must be kept in sync)
- `remove_file(index)` → removes from both arrays at same index
- `set_upload_flag()` → sets `st.session_state["upload"] = True` (triggers PromptProcessor re-augment)

## Key Attributes **[HIGH]** — `session.py:45-65`
- `session_text_file_names: list[str]` — display names of uploaded files
- `session_text_mask_array: list[bool]` — True = file is active/included in context

## See Also
- [Session State Invariants](../schemas/session-state-invariants.md) — paired array rules
- [PromptProcessor](PromptProcessor.md) — consumes session state in augmentation
```

---

## Template 3: Callgraph Page

Use for: function-by-function traces of complex functions (high out-degree or >50 lines).

```markdown
---
covers: [path/file.py]
---
# Call Graph: [function_name or ClassName.method_name]
<!-- last_updated: YYYY-MM-DD | confidence: high|medium|mixed -->

Brief description of what this function does and why it's worth tracing.

## Signature **[HIGH]**
**File**: `path/file.py:line`
```python
def function_name(arg1: Type1, arg2: Type2, ...) -> ReturnType:
```
Called from: `caller_file.py:line` — `calling_function()`

## Trace

### Setup / Validation **[HIGH]**
`:line` → `validation_call()` — validates X, raises `ValueError` if Y
`:line` → `setup_call()` — initializes internal state

### Main Logic **[HIGH]**
`:line` → `if condition:` — branches on [what determines the branch]
  True branch:
    `:line` → `branch_a_function()` — does X, returns Y
  False branch:
    `:line` → `branch_b_function()` — does X, returns Y

### Special Cases **[MEDIUM]**
`:line` → `elif special_case:` — handles [edge case description]
  Inferred from context: this catches [what] to prevent [problem].

### Return Value **[HIGH]**
`:line` → `return (result_a, result_b)` — returns [describe shape and meaning]

## Side Effects **[HIGH]**
- Writes to `st.session_state["key"]` at `:line`
- Calls external API at `:line` (Gemini/Vertex)

## See Also
- [EntityName](../entities/EntityName.md) — state accessed throughout this function
- [RelevantFlow](../execution-flows/flow.md) — the flow that calls this function
```

---

## Template 4: Schema Page

Use for: persistent state structures, data shapes, invariants, storage layouts.

```markdown
---
covers: [path/file.py, path/config.py]
---
# [Schema Name] (e.g. "Session State Invariants" or "GCS Storage Layout")
<!-- last_updated: YYYY-MM-DD | confidence: high|medium|mixed -->

Brief description of what this schema documents and why it matters.

## Rule 1: [Rule Name] **[HIGH]**
**File**: `path/file.py:line` — where this rule is established

Description of the rule in plain language.

```python
# Code example showing the rule
session_state["array_a"].append(value_a)
session_state["array_b"].append(value_b)  # must always stay same length as array_a
```

Consumed by: `other_file.py:line` — `function()` — why it reads this

**What breaks if violated:** [concrete failure mode]

## Rule 2: [Rule Name] **[MEDIUM]**
Inferred from: [how you inferred this rule]

[Description]

## Storage Paths (for storage schemas) **[HIGH]**
**File**: `path/config.py:line` — path constants defined here

```
gs://bucket-name/
  prefix/{entity_id}/
    files/         ← individual uploaded files
    indexes/       ← AI-generated index files
```

## See Also
- [EntityName](../entities/EntityName.md) — creates and mutates this schema
- [RelevantFlow](../execution-flows/flow.md) — the flow most affected by these rules
```

### Real example excerpt (from algm-bigal):

```markdown
---
covers: [adapters/streamlit/session.py, core/prompt_processor.py]
---
# Session State Invariants
<!-- last_updated: 2026-07-06 | confidence: high -->

Critical rules for Streamlit session state that must be maintained or the system silently
produces wrong context (missing files, wrong file set in AI prompt).

## Rule 1: Paired Arrays Must Stay Synchronized **[HIGH]**
**File**: `adapters/streamlit/session.py:120-145`

`session_text_file_names` and `session_text_mask_array` are parallel arrays. Every
append, remove, or reorder must touch BOTH at the SAME index simultaneously.

```python
# CORRECT — both arrays updated together
st.session_state["session_text_file_names"].append(name)
st.session_state["session_text_mask_array"].append(True)

# WRONG — only one array updated; silent length mismatch
st.session_state["session_text_file_names"].append(name)
```

Consumed by: `core/prompt_processor.py:234` — `_augment_with_uploads()` — zips the two
arrays to build the file context for the AI prompt. Length mismatch → IndexError or wrong file.

**What breaks if violated:** Silent context corruption — AI receives wrong file set.

## Rule 2: Upload Flag Gatekeeper **[HIGH]**
**File**: `adapters/streamlit/session.py:189`

`st.session_state["upload"] = True` MUST be set whenever files change
(add, remove, enable, disable). This is the signal that tells PromptProcessor to
re-run augmentation on the next tick.

Consumed by: `core/prompt_processor.py:89` — `augment()` — checks this flag before
rebuilding the file context block in the system role.

**What breaks if violated:** Stale file context — AI sees old file set even after user adds a new file.
```

---

## Template 5: Pattern Page

Use for: a cluster of ≥3 files sharing one repeated architectural shape (detected via graphify
community membership, naming convention, or shared base type).

**One page per cluster, not one page per file.** The value is the narrative "why" that grep
cannot produce, plus a live Recipe command that stays accurate without hand-maintenance.

**Confidence convention:**
- `Shared Structure` is **[MEDIUM]** unless you read source to derive it (then HIGH with citation)
- `Recipe` is **[HIGH]** — it was run and verified at write time
- `Members` is **[HIGH]** — filenames were confirmed to exist at write time

**`covers:` frontmatter for pattern pages** lists every member file (not just the ones
with inline citations) — a pattern page's whole purpose is standing in for per-file pages,
so it needs to show up when any member is edited.

````markdown
---
covers: [path/to/FileA.py, path/to/FileB.py, path/to/FileC.py]
---
# Pattern: [Pattern Name]
<!-- last_updated: YYYY-MM-DD | confidence: high -->

Brief description of the shared architectural shape and which part of the system these files belong to.

## Shared Structure **[MEDIUM]**

What the pattern looks like — the invariant shape across all members. Explain:
- What every member file implements or exposes (e.g. "each exposes a `handle(event)` method")
- What stays the same across members (the contract)
- What varies between members (the per-instance customization)

This is the narrative a grep search cannot produce. Keep it to 3-6 sentences.

## Recipe **[HIGH]**

Run this command to get a live, per-file summary from each member's own self-describing metadata:

```bash
# Example: extract docstrings from Python files
grep -h -A1 '"""' src/handlers/*Handler.py | grep -v '"""' | grep -v '^--$'
```

> Verified: returns non-empty output for all N members as of YYYY-MM-DD.

## Members

- `path/to/FileA.py`
- `path/to/FileB.py`
- `path/to/FileC.py`

## See Also
- [RelatedEntity](../entities/RelatedEntity.md)
- [RelevantFlow](../execution-flows/flow.md)
````

### Real example (illustrative — not from a specific repo):

A codebase has `SlackAdapter.py`, `TeamsAdapter.py`, `EmailAdapter.py`, `WebhookAdapter.py`
all inheriting from `BaseNotificationAdapter` with a shared `send(message, recipient)` contract.

**Shared Structure** (MEDIUM): Each adapter wraps one notification channel. All implement
`send(message, recipient)` and `validate_config()`. What varies: the HTTP client, retry
logic, and auth method specific to each channel.

**Recipe** (HIGH):
```bash
grep -h "description\s*=" src/adapters/*Adapter.py
```
Returns: `description = "Slack"`, `description = "Teams"`, etc. Verified non-empty.

**Members**: 4 filenames, no line numbers.

---

## Log Entry Format

Append to `wiki/log.md` for every change:

```
## [YYYY-MM-DD] [action] | [page-name or "all pages"] | [what happened]
```

Actions: `initial-build`, `update`, `stale-warning`, `lint`, `add-page`, `delete-page`, `considered-declined`

`considered-declined` is required output, not optional — see the third-bucket rule in
`what-to-document.md`. Use it any time you seriously considered a page (a borderline hub,
a near-miss pattern cluster, a Tier-3 file someone might expect coverage for) and decided
against it. State the reason so a later session doesn't re-litigate the same question from
scratch, and doesn't assume silence means "nobody thought about this."

Examples:
```
## [2026-07-06] initial-build | all pages | Wiki created. 8 entity pages, 5 flow pages, 3 callgraphs, 3 schemas.
## [2026-07-08] update | entities/SessionManager.md | Added set_upload_flag() method group; source changed in PR #42.
## [2026-07-09] stale-warning | execution-flows/path-classification.md | st_PATH_injector.py changed; page may be stale.
## [2026-07-10] considered-declined | patterns/NotificationAdapter (candidate) | Only 2 confirmed members (SlackAdapter, TeamsAdapter) share the base type; below the 3-file cluster threshold. Revisit if a third adapter is added.
```
