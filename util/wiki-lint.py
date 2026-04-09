#!/usr/bin/env python3
"""
wiki-lint.py — Automated health checks for the LLM Wiki.

Usage:
    python3 util/wiki-lint.py              # Full lint report (read-only)
    python3 util/wiki-lint.py --fix-stats  # Auto-fix statistics in index.md and overview.md

Checks performed:
    1. stats       — File counts vs index.md/overview.md statistics
    2. dangling    — [[...]] links pointing to non-existent files
    3. orphans     — Pages with no inbound links (excluding index/log/overview)
    4. frontmatter — YAML frontmatter presence and required fields
    5. index-sync  — Bidirectional consistency between index.md entries and actual files
"""
import os
import re
import sys
from pathlib import Path
from collections import defaultdict
from typing import Any, Optional

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = REPO_ROOT / "wiki"
CATEGORIES = {
    "sources": WIKI_DIR / "sources",
    "entities": WIKI_DIR / "entities",
    "concepts": WIKI_DIR / "concepts",
    "synthesis": WIKI_DIR / "synthesis",
}
REQUIRED_FRONTMATTER = {"created", "updated", "type", "tags"}
VALID_TYPES = {"concept", "source", "entity", "synthesis"}
SPECIAL_FILES = {"index.md", "log.md"}  # Skip these in most checks

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def list_md_files(directory: Path) -> list[Path]:
    """List all .md files in a directory (non-recursive)."""
    if not directory.exists():
        return []
    return sorted(f for f in directory.iterdir() if f.suffix == ".md")


def parse_frontmatter(filepath: Path) -> Optional[dict[str, Any]]:
    """Parse YAML frontmatter from a file. Returns None if not present."""
    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return None
    if not content.startswith("---\n"):
        return None
    end_idx = content.find("\n---\n", 4)
    if end_idx == -1:
        end_idx = content.find("\n---", 4)
        if end_idx == -1:
            return None
    yaml_str = content[4:end_idx]
    if HAS_YAML:
        try:
            result = yaml.safe_load(yaml_str)
            return result if isinstance(result, dict) else {}
        except Exception:
            return None
    else:
        # Simple regex-based fallback
        fm: dict[str, Any] = {}
        for line in yaml_str.strip().split("\n"):
            m = re.match(r'^(\w+):\s*(.+)$', line.strip())
            if m:
                key, val = m.group(1), m.group(2).strip()
                if val.startswith("[") and val.endswith("]"):
                    fm[key] = [v.strip() for v in val[1:-1].split(",")]
                else:
                    fm[key] = val
        return fm


def extract_wikilinks(filepath: Path) -> list[str]:
    """Extract all [[target|label]] or [[target]] link targets from a file."""
    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return []
    # Match [[path/to/page|Label]] or [[path/to/page]]
    return re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', content)


def get_all_wiki_pages() -> dict[str, Path]:
    """Return a dict mapping relative wiki path (without .md) to full Path."""
    pages = {}
    for cat_name, cat_dir in CATEGORIES.items():
        for f in list_md_files(cat_dir):
            key = f"{cat_name}/{f.stem}"
            pages[key] = f
    return pages


def read_file(filepath: Path) -> str:
    return filepath.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# Check 1: Statistics
# ---------------------------------------------------------------------------

def check_stats() -> tuple[dict[str, int], list[str]]:
    """Count actual files and compare against index.md / overview.md."""
    issues = []
    counts = {}
    for cat_name, cat_dir in CATEGORIES.items():
        counts[cat_name] = len(list_md_files(cat_dir))
    counts["total"] = sum(counts.values())

    # Check index.md footer
    index_path = WIKI_DIR / "index.md"
    if index_path.exists():
        content = read_file(index_path)
        m = re.search(
            r'\*Total pages:\s*(\d+)\s*\((\d+)\s*sources?,\s*(\d+)\s*entit(?:y|ies),\s*(\d+)\s*concepts?,\s*(\d+)\s*synthesis\)\*',
            content
        )
        if m:
            idx_total, idx_src, idx_ent, idx_con, idx_syn = (int(x) for x in m.groups())
            if idx_src != counts["sources"]:
                issues.append(f"index.md: sources={idx_src}, actual={counts['sources']}")
            if idx_ent != counts["entities"]:
                issues.append(f"index.md: entities={idx_ent}, actual={counts['entities']}")
            if idx_con != counts["concepts"]:
                issues.append(f"index.md: concepts={idx_con}, actual={counts['concepts']}")
            if idx_syn != counts["synthesis"]:
                issues.append(f"index.md: synthesis={idx_syn}, actual={counts['synthesis']}")
            if idx_total != counts["total"]:
                issues.append(f"index.md: total={idx_total}, actual={counts['total']}")
        else:
            issues.append("index.md: Could not parse statistics footer (expected format: *Total pages: N (S sources, E entities, C concepts, Y synthesis)*)")

    # Check overview.md table
    overview_path = WIKI_DIR / "synthesis" / "overview.md"
    if overview_path.exists():
        content = read_file(overview_path)
        table_checks = {
            "sources": (r'\|\s*Sources\s*\|\s*(\d+)\s*\|', counts["sources"]),
            "entities": (r'\|\s*Entity Pages\s*\|\s*(\d+)\s*\|', counts["entities"]),
            "concepts": (r'\|\s*Concept Pages\s*\|\s*(\d+)\s*\|', counts["concepts"]),
            "synthesis": (r'\|\s*Synthesis Pages\s*\|\s*(\d+)\s*\|', counts["synthesis"]),
            "total": (r'\|\s*\*\*Total Pages\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|', counts["total"]),
        }
        for name, (pattern, expected) in table_checks.items():
            m = re.search(pattern, content)
            if m:
                found = int(m.group(1))
                if found != expected:
                    issues.append(f"overview.md: {name}={found}, actual={expected}")
            else:
                issues.append(f"overview.md: Could not parse {name} count from Current State table")

    return counts, issues

# ---------------------------------------------------------------------------
# Check 2: Dangling Links
# ---------------------------------------------------------------------------

def check_dangling_links() -> list[tuple[str, str]]:
    """Find wikilinks pointing to non-existent pages."""
    pages = get_all_wiki_pages()
    dangling = []

    # Collect all .md files in wiki/ (including special files)
    all_files = [WIKI_DIR / "index.md", WIKI_DIR / "log.md"]
    for cat_dir in CATEGORIES.values():
        all_files.extend(list_md_files(cat_dir))

    for filepath in all_files:
        links = extract_wikilinks(filepath)
        for link in links:
            # Normalize: strip leading wiki/ if present
            target = link.strip()
            if target.startswith("wiki/"):
                target = target[5:]

            # Only check internal wiki links (category/page format)
            if "/" not in target:
                continue  # Might be an external or Obsidian-special link

            # Check if the target file exists
            target_path = WIKI_DIR / (target + ".md")
            if not target_path.exists():
                # Also check without category prefix
                source_rel = filepath.relative_to(WIKI_DIR)
                dangling.append((str(source_rel), target))

    return dangling

# ---------------------------------------------------------------------------
# Check 3: Orphan Pages
# ---------------------------------------------------------------------------

def check_orphans() -> list[str]:
    """Find pages that no other page links to."""
    pages = get_all_wiki_pages()
    inbound: dict[str, int] = defaultdict(int)

    # Initialize all pages with 0 inbound links
    for key in pages:
        inbound[key] = 0

    # Count inbound links from all files
    all_files = [WIKI_DIR / "index.md", WIKI_DIR / "log.md"]
    for cat_dir in CATEGORIES.values():
        all_files.extend(list_md_files(cat_dir))

    for filepath in all_files:
        links = extract_wikilinks(filepath)
        for link in links:
            target = link.strip()
            if target.startswith("wiki/"):
                target = target[5:]
            # Normalize to key format
            if target in inbound:
                inbound[target] += 1

    # Orphans: pages with 0 inbound links (excluding synthesis/overview which is a root page)
    orphans = []
    for key, count in sorted(inbound.items()):
        if count == 0 and key != "synthesis/overview":
            orphans.append(key)

    return orphans

# ---------------------------------------------------------------------------
# Check 4: Frontmatter Validation
# ---------------------------------------------------------------------------

def check_frontmatter() -> list[tuple[str, str]]:
    """Validate YAML frontmatter on all wiki pages."""
    issues = []
    for cat_name, cat_dir in CATEGORIES.items():
        for filepath in list_md_files(cat_dir):
            rel = f"{cat_name}/{filepath.name}"
            fm = parse_frontmatter(filepath)
            if fm is None:
                issues.append((rel, "Missing YAML frontmatter"))
                continue
            for field in REQUIRED_FRONTMATTER:
                if field not in fm:
                    issues.append((rel, f"Missing required field: {field}"))
            if "type" in fm and fm["type"] not in VALID_TYPES:
                issues.append((rel, f"Invalid type: '{fm['type']}' (expected one of {VALID_TYPES})"))

    return issues

# ---------------------------------------------------------------------------
# Check 5: Index ↔ Filesystem Sync
# ---------------------------------------------------------------------------

def check_index_sync() -> tuple[list[str], list[str]]:
    """Compare index.md entries against actual filesystem.
    
    Returns:
        (in_index_not_fs, in_fs_not_index)
    """
    index_path = WIKI_DIR / "index.md"
    if not index_path.exists():
        return [], []

    content = read_file(index_path)
    # Extract all [[category/page|...]] links from index
    index_links = set()
    for match in re.finditer(r'\[\[(sources|entities|concepts|synthesis)/([^\]|]+?)(?:\|[^\]]+?)?\]\]', content):
        cat, page = match.group(1), match.group(2)
        index_links.add(f"{cat}/{page}")

    # Get actual files
    actual_files = set()
    for cat_name, cat_dir in CATEGORIES.items():
        for f in list_md_files(cat_dir):
            actual_files.add(f"{cat_name}/{f.stem}")

    in_index_not_fs = sorted(index_links - actual_files)
    in_fs_not_index = sorted(actual_files - index_links)

    return in_index_not_fs, in_fs_not_index

# ---------------------------------------------------------------------------
# Fix: Auto-correct statistics
# ---------------------------------------------------------------------------

def fix_stats(counts: dict[str, int]):
    """Auto-fix statistics in index.md and overview.md."""
    # Fix index.md footer
    index_path = WIKI_DIR / "index.md"
    if index_path.exists():
        content = read_file(index_path)
        new_footer = (
            f"*Last updated: {_today()}*  \n"
            f"*Total pages: {counts['total']} "
            f"({counts['sources']} sources, {counts['entities']} entities, "
            f"{counts['concepts']} concepts, {counts['synthesis']} synthesis)*"
        )
        # Replace existing footer
        content = re.sub(
            r'\*Last updated:.*?\*\s*\n\*Total pages:.*?\*',
            new_footer,
            content,
            flags=re.DOTALL
        )
        index_path.write_text(content, encoding="utf-8")
        print(f"  ✓ Fixed index.md footer")

    # Fix overview.md table
    overview_path = WIKI_DIR / "synthesis" / "overview.md"
    if overview_path.exists():
        content = read_file(overview_path)
        replacements = {
            r'(\|\s*Sources\s*\|\s*)\d+(\s*\|)': rf'\g<1>{counts["sources"]}\2',
            r'(\|\s*Entity Pages\s*\|\s*)\d+(\s*\|)': rf'\g<1>{counts["entities"]}\2',
            r'(\|\s*Concept Pages\s*\|\s*)\d+(\s*\|)': rf'\g<1>{counts["concepts"]}\2',
            r'(\|\s*Synthesis Pages\s*\|\s*)\d+(\s*\|)': rf'\g<1>{counts["synthesis"]}\2',
            r'(\|\s*\*\*Total Pages\*\*\s*\|\s*\*\*)\d+(\*\*\s*\|)': rf'\g<1>{counts["total"]}\2',
        }
        for pattern, repl in replacements.items():
            content = re.sub(pattern, repl, content)
        # Also update frontmatter updated date
        content = re.sub(r'(updated:\s*)\S+', rf'\g<1>{_today()}', content, count=1)
        overview_path.write_text(content, encoding="utf-8")
        print(f"  ✓ Fixed overview.md Current State table")


def _today() -> str:
    from datetime import date
    return date.today().isoformat()

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    fix_mode = "--fix-stats" in sys.argv

    print("=" * 60)
    print("  LLM Wiki Lint Report")
    print("=" * 60)
    print()

    total_issues = 0

    # 1. Statistics
    print("1. STATISTICS CHECK")
    print("-" * 40)
    counts, stat_issues = check_stats()
    print(f"   Actual: {counts['sources']} sources, {counts['entities']} entities, "
          f"{counts['concepts']} concepts, {counts['synthesis']} synthesis = {counts['total']} total")
    if stat_issues:
        for issue in stat_issues:
            print(f"   ✗ {issue}")
        total_issues += len(stat_issues)
        if fix_mode:
            print()
            print("   Applying fix...")
            fix_stats(counts)
    else:
        print("   ✓ All statistics match")
    print()

    # 2. Dangling Links
    print("2. DANGLING LINKS")
    print("-" * 40)
    dangling = check_dangling_links()
    if dangling:
        for source, target in dangling:
            print(f"   ✗ {source} → [[{target}]] (target not found)")
        total_issues += len(dangling)
    else:
        print("   ✓ No dangling links found")
    print()

    # 3. Orphan Pages
    print("3. ORPHAN PAGES (no inbound links)")
    print("-" * 40)
    orphans = check_orphans()
    if orphans:
        for page in orphans:
            print(f"   ⚠ {page}")
        total_issues += len(orphans)
    else:
        print("   ✓ No orphan pages found")
    print()

    # 4. Frontmatter Validation
    print("4. FRONTMATTER VALIDATION")
    print("-" * 40)
    fm_issues = check_frontmatter()
    if fm_issues:
        for filepath, issue in fm_issues:
            print(f"   ✗ {filepath}: {issue}")
        total_issues += len(fm_issues)
    else:
        print("   ✓ All pages have valid frontmatter")
    print()

    # 5. Index ↔ Filesystem Sync
    print("5. INDEX ↔ FILESYSTEM SYNC")
    print("-" * 40)
    in_index_not_fs, in_fs_not_index = check_index_sync()
    if in_index_not_fs:
        print("   In index.md but NOT on filesystem:")
        for entry in in_index_not_fs:
            print(f"   ✗ {entry}")
        total_issues += len(in_index_not_fs)
    if in_fs_not_index:
        print("   On filesystem but NOT in index.md:")
        for entry in in_fs_not_index:
            print(f"   ⚠ {entry}")
        total_issues += len(in_fs_not_index)
    if not in_index_not_fs and not in_fs_not_index:
        print("   ✓ Index and filesystem are in sync")
    print()

    # Summary
    print("=" * 60)
    if total_issues == 0:
        print(f"  ✓ ALL CHECKS PASSED — Wiki is healthy!")
    else:
        print(f"  ✗ {total_issues} issue(s) found")
        if not fix_mode and any(stat_issues):
            print(f"  Tip: Run with --fix-stats to auto-correct statistics")
    print("=" * 60)

    return 0 if total_issues == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
