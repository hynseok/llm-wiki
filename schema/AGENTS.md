# AGENTS.md - LLM Wiki Schema

This file defines the structure, conventions, and workflows for maintaining this LLM Wiki.

## Prerequisites

### qmd (Query Markup Documents)

This wiki uses [qmd](https://github.com/tobi/qmd) for hybrid search (BM25 + vector + LLM reranking), all running locally.

**Check if qmd is set up:**
```bash
qmd status
```

**If not installed or not configured, run the setup script:**
```bash
bash util/setup-qmd.sh
```

This installs qmd, registers `wiki/` as a collection, adds context descriptions, and generates embeddings.

**After ingesting new pages, re-index:**
```bash
qmd update && qmd embed
```

## Directory Structure

```
llm-wiki-private/
├── raw/              # Original source documents (immutable)
│   ├── papers/       # PDF papers
│   ├── web/          # Web-clipped HTML
│   ├── lecture-notes/ # Lecture PDFs
│   └── assets/       # Downloaded images and attachments
├── wiki/             # LLM-generated knowledge base
│   ├── index.md      # Content catalog - START HERE
│   ├── log.md        # Chronological activity log
│   ├── sources/      # Source summaries
│   ├── entities/     # Named entities (people, organizations, products)
│   ├── concepts/     # Abstract concepts and ideas
│   └── synthesis/    # Overview and synthesis pages
├── schema/           # Configuration and schemas
│   └── AGENTS.md     # This file
└── util/             # Utility tools
    ├── wiki-lint.py  # Automated wiki health checks
    ├── setup-qmd.sh  # qmd installation and setup
    └── pdf-extract/  # PDF text extraction tool
```

## Conventions

### File Naming
- Use kebab-case for all filenames: `my-page-name.md`
- Prefer lowercase: `concepts/` not `Concepts/`
- Use descriptive names that work as links

### YAML Frontmatter (REQUIRED)

Every wiki page MUST have YAML frontmatter at the top of the file. This is required for Obsidian Dataview compatibility and consistent metadata tracking.

```yaml
---
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: concept | source | entity | synthesis
tags: [tag1, tag2]
source_count: N          # (sources only) number of raw sources referenced
aliases: [Alias Name]    # (optional) alternative display names
---
```

**Rules:**
- `created` and `updated` are ISO date strings
- `type` must be one of: `concept`, `source`, `entity`, `synthesis`
- `tags` is a YAML list (not `#tag` syntax)
- `updated` MUST be refreshed whenever the page content is modified
- Do NOT use footer metadata (`---\nCreated: ...\nTags: #...`); use YAML frontmatter only

### Wiki Page Format
```markdown
---
created: 2026-04-06
updated: 2026-04-07
type: concept
tags: [security, hardware]
---
# Page Title

> One-line summary of the page content

## Overview
Main content here...

## Related
- [[concepts/related-page|Related Page]]
- [[entities/related-entity|Entity]]

## Sources
- [[sources/source-file-name|Source Title]]
```

### Index Format (index.md)
Organized by category with links and one-line summaries:
```markdown
# Index

> Catalog of all pages in the LLM Wiki

## Sources
- [[sources/article-name|Article Title]] — Brief description

## Entities
- [[entities/person-name|Person Name]] — Who they are

## Concepts
- [[concepts/concept-name|Concept Name]] — What it means

## Synthesis
- [[synthesis/overview|Overview]] — Big picture view

---
*Last updated: YYYY-MM-DD*
*Total pages: N (S sources, E entities, C concepts, Y synthesis)*
```

**CRITICAL: The footer statistics MUST be computed by counting actual entries in each section, not from memory or previous values.**

### Log Format (log.md)
Append-only with consistent prefix for parsing:
```markdown
## [YYYY-MM-DD] ingest | Source Title
Summary of what was ingested and key updates made.

## [YYYY-MM-DD] query | Question asked
Summary of query and any pages created.

## [YYYY-MM-DD] lint | Health check
Issues found and fixes applied.
```

## Workflows

### Ingest Flow
1. Read the source document from `raw/`
2. Discuss key takeaways with user
3. Create/update source summary in `wiki/sources/`
4. Update relevant entity pages in `wiki/entities/`
5. Update relevant concept pages in `wiki/concepts/`
6. Update synthesis pages as needed
7. **Update `wiki/index.md`** — add new entries AND recount statistics
8. **Update `wiki/synthesis/overview.md`** — update Current State table with actual file counts
9. Append entry to `wiki/log.md`
10. **Re-index for search** — `qmd update && qmd embed`

> [!IMPORTANT]
> Steps 7-8: After creating/deleting pages, run `python3 util/wiki-lint.py --fix-stats`
> to automatically update statistics in both index.md and overview.md.
> Never rely on previous counts — always verify by running the tool.
>
> Step 10: Always re-index after ingesting to keep qmd search up-to-date.

### Query Flow

Use qmd for efficient page discovery instead of manually scanning index.md.

**Step 1: Search for relevant pages**
```bash
# Hybrid search (best quality — BM25 + vector + reranking)
qmd query "your question here" -c wiki

# Fast keyword search (when you know exact terms)
qmd search "cache coherence" -c wiki

# Semantic search (when exploring conceptually related topics)
qmd vsearch "how do operating systems protect kernel memory" -c wiki
```

**Step 2: Retrieve top results**
```bash
# Get a specific page by path
qmd get "concepts/cache-coherence.md"

# Batch retrieve multiple related pages
qmd multi-get "concepts/cache-*.md"
```

**Step 3: Synthesize and respond**
- Read the retrieved pages
- Synthesize answer with `[[wikilink]]` citations
- If answer required significant synthesis, save as a new wiki page

**Step 4: Maintain**
- If new pages created: run `python3 util/wiki-lint.py --fix-stats` and `qmd update && qmd embed`
- Append entry to `wiki/log.md`

**Fallback (if qmd is unavailable):**
1. Read `wiki/index.md` to find relevant pages manually
2. Read specific pages needed for the answer

### Lint Flow

**Step 1: Run automated checks**
```bash
python3 util/wiki-lint.py
```

This automatically checks:
1. **Statistics** — index.md and overview.md counts vs actual file counts
2. **Dangling links** — All `[[...]]` links resolve to existing files
3. **Orphan pages** — Pages with no inbound links
4. **Frontmatter** — Valid YAML frontmatter with required fields
5. **Index sync** — Bidirectional consistency between index.md and filesystem

To auto-fix statistics: `python3 util/wiki-lint.py --fix-stats`

**Step 2: LLM semantic checks** (cannot be automated)
6. **Stale claims** — Identify content superseded by newer sources
7. **Cross-reference quality** — Verify links are semantically appropriate
8. **Content contradictions** — Check for conflicting information across pages

**Step 3: Fix and log**
9. Fix all issues found
10. Append findings and fixes to `wiki/log.md`

## CRITICAL: Selective Page Loading Protocol

To prevent LLM context overflow, use **qmd search** as the primary page discovery mechanism.

### 1. Search First, Load Selectively

Do NOT start by reading all of index.md. Use qmd to find exactly the pages you need:

```bash
# For specific questions — hybrid search finds the best pages
qmd query "your question" -c wiki -n 5

# For known terms — fast keyword match
qmd search "term" -c wiki

# For conceptual exploration — semantic similarity
qmd vsearch "abstract concept description" -c wiki
```

### 2. Loading Strategy by Query Type

| Query Type | qmd Command | Then Load |
|------------|-------------|----------|
| Specific topic | `qmd query "topic"` | Top 1-3 concept pages |
| Person/Org | `qmd search "name"` | Matching entity page |
| Paper details | `qmd search "paper-title"` | Source page + related concepts |
| Comparison | `qmd query "A vs B"` | Top results for both |
| Broad overview | `qmd get "synthesis/overview.md"` | Synthesis page only |

### 3. Never Load All Pages
❌ WRONG: Loading all wiki pages at once
❌ WRONG: Reading entire index.md for every query
✅ CORRECT: `qmd query` → load top results → answer
✅ FALLBACK: If qmd unavailable, read index.md → identify relevant → load specific pages

### 4. Context Budget Management
```
Total Context Budget: ~250k tokens
- Reserve 50k for conversation history
- Reserve 50k for wiki content
- Reserve 50k for response generation

If wiki grows large (>50k tokens for selected pages):
→ Use qmd with smaller -n limit
→ Use synthesis pages (shorter summaries)
→ Ask user to specify narrower scope
```

### 5. Example: Answering a Question

**User asks:** "What is extensible operating system?"

**WRONG approach:**
```
❌ Read all wiki/pages/*
❌ Read entire index.md every time
```

**CORRECT approach:**
```bash
# 1. Search
qmd query "extensible operating system" -c wiki -n 3
# → Returns: concepts/extensible-operating-system.md (score: 0.95)
#            sources/spinos.md (score: 0.87)
#            synthesis/operating-systems-research.md (score: 0.72)

# 2. Load top result
qmd get "concepts/extensible-operating-system.md"
# → Read and answer from this page

# 3. (Optional) Load related source if more detail needed
qmd get "sources/spinos.md"
```

### 6. Handling Large Wikis

As the wiki grows, qmd search becomes increasingly valuable:
1. Use `qmd query` with `--min-score 0.3` to filter low-relevance results
2. Use synthesis pages as first tier for broad questions
3. Use `qmd multi-get` with glob patterns for batch retrieval
4. Ask user to specify narrower scope if results are too broad

## Key Principles

1. **Raw sources are immutable** — Never edit files in `raw/`
2. **Wiki is LLM-maintained** — I create and update all wiki content
3. **Human curates, LLM maintains** — You direct; I do the bookkeeping
4. **Cross-references matter** — Link liberally between pages
5. **Log everything** — Keep chronological record of all activity
6. **Compound knowledge** — Good answers and analyses become wiki pages
7. **SELECTIVE LOADING** — Never load all pages; always start with index
8. **YAML frontmatter** — Every page must have valid frontmatter
9. **Statistics accuracy** — Always verify counts against actual files

## CRITICAL: Prevent Dangling Links

When creating or editing wiki pages, you MUST ensure all internal links point to existing pages.

### Before Creating a Link
**ALWAYS check if the target page exists:**
```bash
# Check if concept page exists (use relative paths from repo root)
ls wiki/concepts/target-page.md

# Or check via grep in index
grep "target-page" wiki/index.md
```

### If Target Does Not Exist
**You MUST create the target page before adding the link.**

**Options:**
1. **Create full concept page** — If the concept is important and well-understood
2. **Create stub page** — If minimal content suffices for now
   ```markdown
   ---
   created: YYYY-MM-DD
   updated: YYYY-MM-DD
   type: concept
   tags: [tag]
   ---
   # Concept Name

   > Brief description

   ## Overview
   Summary of the concept...

   ## Related
   - [[concepts/related-concept|Related Concept]]
   ```

### Workflow for Adding Links
```
1. Identify concept to link
2. Check if page exists in concepts/
3. IF exists: Add the link
   IF not exists: Create the page first, then add the link
4. Update index.md if new page created (including statistics)
5. Update log.md
```

### Detecting Dangling Links
Run the lint tool to find broken references:
```bash
python3 util/wiki-lint.py
```
The tool checks all `[[...]]` links across all wiki pages and reports any that point to non-existent files.

### Fixing Dangling Links
When dangling links are found:
1. Create appropriate concept pages (with YAML frontmatter)
2. Update index.md with new entries
3. Run `python3 util/wiki-lint.py --fix-stats` to update statistics
4. Log the fix in log.md

## Troubleshooting

### Context Overflow
If you hit context limits:
1. I will load only index.md
2. Ask you to specify which pages/topics you need
3. Load only those specific pages

### PDF Ingest Workflow

For PDF analysis, use the local `pdf-extract` tool:

**Step 1: Extract text directly from raw file**
```bash
node util/pdf-extract/pdf-extract.js raw/papers/PAPER.pdf
```

**Step 2: Analyze extracted text with LLM**
- Use extracted text as input to agent
- Summarize and identify key information
- Create/update wiki pages (with YAML frontmatter)

**Notes:**
- `pdf-extract.js` uses pdfjs-dist for reliable text extraction
- No need to copy PDFs — use them directly from `raw/` directory
- All paths are relative to the repository root

**Fallback:**
If pdf-extract.js fails, use manual text extraction or ask user for key points.

## Maintenance Guidelines

### File Update Strategy

When updating frequently-modified metadata files (`index.md`, `log.md`, `overview.md`):

**❌ Avoid: `edit` tool**
- Requires exact text matching including whitespace/newlines
- Fragile: small changes break subsequent edits
- Error-prone with complex tables or code blocks

**✅ Use: `write` tool**
- Replaces entire file atomically
- No exact text matching required
- Consistent and reliable
- Read → Modify → Write pattern

**Example:**
```
1. Read existing file content
2. Modify content in memory
3. Write entire file back with changes
```

**Verification:**
After updates, verify consistency:
```bash
python3 util/wiki-lint.py
```
