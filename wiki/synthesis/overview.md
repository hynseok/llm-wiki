---
created:
updated:
type: synthesis
tags: [overview, index, llm-wiki]
---
# LLM Wiki Overview

> Big picture view of this knowledge base

## What Is This?

This is an LLM-maintained knowledge base following Andrej Karpathy's [LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

## Current State

### 1. Knowledge Management
The wiki itself demonstrates:
- [[sources/llm-wiki-karpathy|LLM Wiki Pattern]] — This knowledge base architecture
- [[concepts/rag-vs-wiki|RAG vs Wiki]] — Retrieval vs persistent knowledge
- [[concepts/knowledge-compounding|Knowledge Compounding]] — Accumulating value over time

## How to Use This Wiki

1. **Start with Index** — Browse `wiki/index.md` for content catalog
2. **Explore by Theme** — Use synthesis pages for topic overviews
3. **Dive Deep** — Follow links to specific concepts and sources
4. **Add Knowledge** — Drop sources in `raw/`, I'll process them
5. **Query** — Ask questions, I'll search and synthesize

## Best Practices

✅ **DO:**
- Start with `index.md` for navigation
- Use synthesis pages for broad understanding
- Follow links to explore connections
- Ask specific questions for targeted answers

❌ **DON'T:**
- Load all pages at once (causes context overflow)
- Edit `raw/` files directly (they're immutable sources)
- Create orphan pages without cross-references
