---
created: 2026-04-06
updated: 2026-04-06
type: source
tags: [llm, knowledge-base, rag, obsidian, architecture]
---
# llm-wiki-karpathy

> Andrej Karpathy's pattern for building persistent, compounding knowledge bases using LLMs

**Source:** [[99-llm-wiki/raw/llm-wiki-karpathy|llm-wiki-karpathy]]
**Author:** Andrej Karpathy  
**Ingested:** 2026-04-06

## Summary

Karpathy proposes an alternative to traditional RAG (Retrieval-Augmented Generation) systems. Instead of re-deriving knowledge from raw documents on every query, an LLM incrementally builds and maintains a structured markdown wiki that persists across sessions.

The key insight: **the wiki is a persistent, compounding artifact**. Cross-references are already established, contradictions flagged, synthesis reflects all prior reading. The knowledge base gets richer with every source added.

## Key Concepts

- **Three-layer architecture**: Raw sources (immutable) → Wiki (LLM-maintained) → Schema (configuration)
- **Three core workflows**: Ingest, Query, Lint
- **Human curates, LLM maintains**: Human sources and asks questions; LLM handles all bookkeeping

## Core Principles

1. Raw sources never change — they are the source of truth
2. LLM owns the wiki layer entirely — creates, updates, cross-references
3. Cross-references are first-class — link liberally between pages
4. Good answers become wiki pages — explorations compound
5. Maintenance cost near zero — LLMs don't get bored or forget

## Related Pages

- [[concepts/rag-vs-wiki|RAG vs Wiki Pattern]] — Comparison with traditional retrieval
- [[concepts/knowledge-compounding|Knowledge Compounding]] — How knowledge accumulates over time
- [[entities/andrej-karpathy|Andrej Karpathy]] — Author background

## Notable Quotes

> "The tedious part of maintaining a knowledge base is not the reading or the thinking — it's the bookkeeping."

> "Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase."
