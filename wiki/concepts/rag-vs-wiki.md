---
created: 2026-04-06
updated: 2026-04-06
type: concept
tags: [rag, wiki, knowledge-management, llm, architecture]
---
# RAG vs Wiki Pattern

> Two approaches to knowledge retrieval with LLMs

## RAG (Retrieval-Augmented Generation)

**How it works:**
1. Store documents in vector database
2. At query time, retrieve relevant chunks
3. LLM generates answer from retrieved context

**Characteristics:**
- Knowledge re-derived from scratch every query
- No persistence between queries
- Requires embedding infrastructure
- Scales well to large document sets

**Examples:** NotebookLM, ChatGPT file uploads, most enterprise RAG systems

## Wiki Pattern

**How it works:**
1. LLM reads sources and extracts key information
2. Integrates into structured, interlinked wiki
3. Updates entity pages, concept summaries, cross-references
4. Query against compiled wiki, not raw sources

**Characteristics:**
- Knowledge compiled once, kept current
- Persistent, compounding artifact
- Cross-references already established
- Contradictions flagged during ingest
- Works well at moderate scale (~100s sources)

**Examples:** Karpathy's LLM Wiki, manually maintained wikis (Wikipedia, fan wikis)

## Comparison

| Aspect | RAG | Wiki |
|--------|-----|------|
| Persistence | None | Full |
| Cross-references | Generated on demand | Pre-established |
| Contradiction handling | Per-query | Flagged during ingest |
| Maintenance burden | Low (automated) | Low (LLM-handled) |
| Infrastructure | Vector DB required | Filesystem only |
| Scale | Large (1000s docs) | Moderate (100s docs) |
| Synthesis depth | Limited by context window | Full wiki available |

## When to Use Which

**Use RAG when:**
- Document collection is very large (1000s+)
- Answers don't need deep synthesis across many sources
- Infrastructure team available
- One-off queries, not ongoing research

**Use Wiki when:**
- Building knowledge over time
- Deep synthesis and connections matter
- Cross-document contradictions important
- Prefer simple file-based system
- Research/deep-dive use case

## Hybrid Approaches

Some systems combine both:
- Use wiki for structured, maintained knowledge
- Use RAG for large, unstructured document collections
- Build search tools (like qmd) for wiki when it grows

## Related

- [[sources/llm-wiki-karpathy|LLM Wiki Pattern]] — Original proposal
- [[concepts/knowledge-compounding|Knowledge Compounding]] — How wiki accumulates value
