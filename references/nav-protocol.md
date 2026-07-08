# Navigation Protocol

Exact text to add to AGENTS.md or CLAUDE.md. Copy-paste verbatim.
Place BEFORE any other content in the file.

---

## Section 1: Mandatory Codebase Navigation Protocol

Paste this at the very top of AGENTS.md or CLAUDE.md (before anything else):

```markdown
## MANDATORY: Codebase Navigation Protocol

Before reading any source file for debugging, implementing changes, or answering
questions about the code — follow this order:

1. **GRAPH FIRST** — Query `graphify-out/` to understand structural relationships.
   Which community does this code live in? What are the god nodes? Who calls what?
   ```bash
   graphify query "where is X implemented?"
   graphify query "what calls SessionManager?"
   graphify path "ModuleA" "ModuleB"
   graphify explain "ClassName"
   ```

2. **WIKI SECOND** — Check `wiki/` for the relevant execution-flow or entity page.
   Start at `wiki/index.md`. Pre-synthesized call chains with confidence levels and
   `file:line` references are faster and more reliable than cold-reading source.

3. **CODE LAST** — Only after steps 1 and 2, open specific source files that the
   graph and wiki have identified. Never cold-read a large file without graph/wiki
   context first.

**This protocol applies to ALL interactions: debugging, feature work, code review,
refactoring, answering questions. The graph and wiki exist to prevent re-deriving
knowledge on every session. Use them.**
```

---

## Section 2: LLM Wiki Maintenance Protocol

Paste this immediately after Section 1:

```markdown
## LLM Wiki

The `wiki/` directory is an LLM-maintained knowledge base documenting how this
codebase executes end-to-end — exact function call chains with confidence levels
and `file:line` references.

### Wiki structure

```
wiki/
  index.md                  # Master index — navigation starts here
  log.md                    # Append-only history: ## [DATE] action | page | notes
  overview.md               # System summary and main entry points
  execution-flows/          # End-to-end feature flows (entry point → response)
  entities/                 # Major classes and modules (god nodes from graphify)
  callgraphs/               # Function-by-function traces of complex functions
  schemas/                  # Data invariants, storage layouts, state rules
```

### Confidence markers

Every factual claim in every wiki page carries one of:
- **[HIGH]** — directly read in source, has `file.py:line` citation. No exceptions.
- **[MEDIUM]** — logically inferred from code structure. No citation required.
- **[LOW]** — graphify inferred edge; not traced directly in source.

### Update workflow (when you read changed source files)

When you read a source file and learn something new or find a wiki claim is wrong:
1. Check `wiki/index.md` to find the affected page(s)
2. Update those pages — fix wrong claims, update `file.py:line` citations if lines moved
3. Update the `<!-- last_updated: YYYY-MM-DD -->` comment to today
4. Append to `wiki/log.md`: `## [DATE] update | [page] | [what changed]`
5. For claims you're unsure about: add `> ⚠️ Possible stale info — [reason]` rather than deleting

### Query workflow (when answering a codebase question)

1. Check `wiki/index.md` for relevant pages
2. Read those pages — pre-synthesized call chains
3. If the wiki doesn't have the answer, trace the code and **add the finding to the wiki**

### Lint signals (flag proactively when you notice them)

- Pages with `<!-- last_updated -->` date older than the `git log` date for cited files
- Claims without a confidence marker
- Relative links (`../entities/Name.md`) that don't resolve to a real file
- Pages not linked from `wiki/index.md`
- `**[HIGH]**` claims missing a `file.py:line` citation

Run `/llm-wiki lint` for a full health check.
```
```
