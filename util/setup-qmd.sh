#!/usr/bin/env bash
#
# setup-qmd.sh — Initialize qmd for the LLM Wiki
#
# Usage:
#   bash util/setup-qmd.sh
#
# This script:
#   1. Checks if qmd is installed, installs if missing
#   2. Registers wiki/ as a qmd collection
#   3. Adds context descriptions for search relevance
#   4. Generates embeddings (with multilingual model for CJK content)
#

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WIKI_DIR="$REPO_ROOT/wiki"

echo "=== qmd Setup for LLM Wiki ==="
echo ""

# -----------------------------------------------------------------------
# 1. Check / Install qmd
# -----------------------------------------------------------------------
if command -v qmd &>/dev/null; then
    echo "✓ qmd is already installed: $(qmd --version 2>/dev/null || echo 'version unknown')"
else
    echo "✗ qmd not found. Installing..."
    if command -v npm &>/dev/null; then
        npm install -g @tobilu/qmd
    elif command -v bun &>/dev/null; then
        bun install -g @tobilu/qmd
    else
        echo "ERROR: Neither npm nor bun found. Please install Node.js >= 22 or Bun >= 1.0.0 first."
        exit 1
    fi
    echo "✓ qmd installed"
fi

echo ""

# -----------------------------------------------------------------------
# 2. Register wiki/ as a collection
# -----------------------------------------------------------------------
echo "Registering wiki/ collection..."

# Remove existing collection if present (idempotent)
qmd collection remove wiki 2>/dev/null || true
qmd collection add "$WIKI_DIR" --name wiki

echo "✓ Collection 'wiki' registered at $WIKI_DIR"
echo ""

# -----------------------------------------------------------------------
# 3. Add context descriptions
# -----------------------------------------------------------------------
echo "Adding context descriptions..."

qmd context add qmd://wiki \
    "LLM-maintained knowledge base covering hardware security, operating systems, computer architecture, and machine learning security research"
qmd context add qmd://wiki/sources \
    "Source summaries of academic papers, lectures, and documentation"
qmd context add qmd://wiki/concepts \
    "Abstract concept definitions with cross-references"
qmd context add qmd://wiki/entities \
    "Named entities: people, universities, organizations"
qmd context add qmd://wiki/synthesis \
    "High-level overview and cross-cutting synthesis pages"

echo "✓ Context descriptions added"
echo ""

# -----------------------------------------------------------------------
# 4. Generate embeddings
# -----------------------------------------------------------------------
echo "Generating embeddings..."
echo "  (Using Qwen3 multilingual model for CJK support)"

export QMD_EMBED_MODEL="hf:Qwen/Qwen3-Embedding-0.6B-GGUF/Qwen3-Embedding-0.6B-Q8_0.gguf"
qmd embed

echo ""
echo "✓ Embeddings generated"

# -----------------------------------------------------------------------
# Done
# -----------------------------------------------------------------------
echo ""
echo "=== Setup Complete ==="
echo ""
echo "Usage:"
echo "  qmd query \"your question\" -c wiki    # Hybrid search (best quality)"
echo "  qmd search \"keyword\" -c wiki          # Fast keyword search"
echo "  qmd vsearch \"concept\" -c wiki         # Semantic search"
echo "  qmd get \"concepts/page-name.md\"       # Retrieve specific page"
echo ""
echo "After ingesting new pages, re-index with:"
echo "  qmd update && qmd embed"
