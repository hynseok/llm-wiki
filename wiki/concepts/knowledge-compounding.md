---
created: 2026-04-06
updated: 2026-04-06
type: concept
tags: [knowledge-management, compounding, llm, wiki]
---
# Knowledge Compounding

> The accumulation of value in a maintained knowledge base over time

## Definition

Knowledge compounding is the phenomenon where a knowledge base becomes more valuable as it grows, because:

1. **Cross-references multiply** — Each new concept connects to existing ones
2. **Synthesis deepens** — Overview pages incorporate more sources
3. **Contradictions surface** — Conflicts between sources become visible
4. **Gaps become apparent** — Missing information reveals itself

## Why It Matters

Traditional RAG systems don't compound — each query starts fresh. A wiki compounds because:

- The LLM has already done the work of extraction and integration
- Connections between ideas are already mapped
- Historical context is preserved

## The Formula

```
Wiki Value = Sources × Connections × Synthesis Depth
```

As sources increase:
- Raw information grows linearly
- Potential connections grow quadratically
- Synthesis depth grows with investment

## Example: Reading a Book

**Without compounding (RAG-style):**
- Upload book PDF
- Ask questions → LLM retrieves chunks
- Each answer independent
- No accumulation between queries

**With compounding (Wiki-style):**
- Ingest chapter by chapter
- Build character pages, theme pages, plot summaries
- Cross-references link characters to themes to events
- By the end: rich companion wiki like Tolkien Gateway

## Requirements for Compounding

1. **Persistence** — Knowledge must be stored, not regenerated
2. **Structure** — Information needs organization (entities, concepts, sources)
3. **Maintenance** — Updates when new information arrives
4. **Cross-referencing** — Links between related ideas

## Why Humans Fail at Compounding

Humans abandon wikis because:
- Maintenance burden grows faster than value
- Bookkeeping is tedious (updating cross-references, noting contradictions)
- Easy to forget to update related pages
- Touching 15 files for one new source is exhausting

## Why LLMs Succeed

LLMs enable compounding because:
- Don't get bored with maintenance
- Don't forget cross-references
- Can touch 15 files in one pass
- Cost of maintenance → near zero

## Related

- [[sources/llm-wiki-karpathy|LLM Wiki Pattern]] — Architecture that enables compounding
- [[concepts/rag-vs-wiki|RAG vs Wiki]] — Comparison of approaches
