"""Generate CLAUDE.md from vault.yaml configuration."""

from pathlib import Path

from rich.console import Console

from vault_tools.config import VAULT_ROOT, get_folders, load_config

console = Console()


def run() -> None:
    """Generate CLAUDE.md with accurate folder structure from vault.yaml."""
    cfg = load_config()
    folders = get_folders()
    vault_name = cfg["vault"]["name"]

    # Build folder tree
    folder_lines = []
    folder_map = {
        "zettelkasten": ("Atomic notes, ideas, concepts (Zettelkasten method)", "Ideas, concepts, observations that can stand alone and be linked"),
        "projects": ("Project notes and active work", "Active project documentation, research, production notes"),
        "tools": ("Tooling built around this Obsidian vault", "Articles about tools built, configured, or evaluated for use with the vault"),
        "ai": ("AI tools, MCP servers, LLM ecosystem", "AI tool evaluations, MCP server notes, LLM research, AI integration guides"),
        "personal": ("Personal life notes", "Personal notes organized by category"),
        "work": ("Work-related notes organized by company/project", "Work project documentation"),
        "tech_notes": ("Technical knowledge base", "Tutorials, how-tos, technical references"),
        "anki": ("Anki flashcard content", "Flashcard decks and study materials"),
        "references": ("Reference materials and external content", "Zotero exports, citations, reference notes"),
        "archive": ("Archived/deprecated notes", "Completed or deprecated notes moved here for archival"),
        "attachments": ("Attachments (images, PDFs, etc.)", "Binary files referenced by notes"),
        "templates": ("Obsidian templates", "Note templates for quick creation"),
    }

    # Generate the tree view
    tree_entries = []
    for key, folder_name in folders.items():
        desc = folder_map.get(key, ("", ""))[0]
        padding = " " * max(0, 30 - len(folder_name))
        tree_entries.append(f"├── {folder_name}/{padding}# {desc}")

    # Add fixed entries
    tree_entries.append(f"├── src/vault_tools/{'':>14}# Python package for vault maintenance (pixi-managed)")
    tree_entries.append(f"└── Vault Dashboard.md{'':>9}# Main dashboard")

    tree = "\n".join(tree_entries)

    # Generate placement guide
    placement_rows = []
    plans_dir = cfg["paths"]["plans_dir"]
    tech_notes_dir = cfg["paths"]["tech_notes_dir"]

    placement_rows.append(f'| Claude Code plan | `{plans_dir}/` |')
    placement_rows.append(f'| Claude Code prompt/requirements | `{tech_notes_dir}/Claude Code Prompts/` |')
    placement_rows.append(f'| Technical how-to | `{tech_notes_dir}/` (root or relevant subfolder) |')
    placement_rows.append(f'| Obsidian tooling (vault-tools, MCP configs) | `{folders["tools"]}/` |')
    placement_rows.append(f'| AI tools, MCP servers, LLM research | `{folders["ai"]}/` |')
    placement_rows.append(f'| Personal life notes | `{folders["personal"]}/` |')
    placement_rows.append(f'| Work project notes | `{folders["work"]}/` |')
    placement_rows.append(f'| Standalone idea/concept | `{folders["zettelkasten"]}/` |')
    placement_rows.append(f'| Image/PDF attachment | `{folders["attachments"]}/` |')
    placement_rows.append(f'| Archived content | `{folders["archive"]}/` |')

    placement_table = "\n".join(placement_rows)

    # Build folder purposes section
    folder_purposes = []
    for key, folder_name in folders.items():
        if key in folder_map:
            purpose, place_here = folder_map[key]
            folder_purposes.append(f"""### {folder_name}/
**Purpose:** {purpose}
**Place here:** {place_here}
""")

    folder_purposes_text = "\n".join(folder_purposes)

    content = f"""# Obsidian Vault Structure Map

This document helps Claude Code understand where to find and place documents in this vault.

---

## Vault Root Structure

```
{vault_name}/
{tree}
```

---

## Folder Purposes and Placement Rules

{folder_purposes_text}
---

## Quick Placement Guide

| Content Type | Place In |
|--------------|----------|
{placement_table}

---

## Naming Conventions

- **Files:** Descriptive titles in Title Case (e.g., "My Tech Note.md")
- **Folders:** Use existing folder names; create new only if needed
- **Tags:** Use `#tech-note`, `#devops`, `#quality`, etc. in frontmatter

---

## Frontmatter Template

All notes use proper YAML frontmatter with `---` fences:

```yaml
---
date: YYYYMMDD
status: idea | tech-note | MOC | project | work | personal | reference
tags:
  - tag1
  - tag2
related:
  - "[[Related Note 1]]"
  - "[[Related Note 2]]"
---
```

**Tag format:** Use `#hashtag` style (not `[[WikiLink]]` style)

---

## Special Files

| File | Purpose |
|------|---------|
| `Vault Dashboard.md` | Main navigation dashboard |

---

## Vault Tools CLI

Managed via pixi. Install with `pixi install` in vault root.

### Usage

```bash
# Via pixi run
pixi run vault-tools --help
pixi run vault-tools sync-plans --dry-run

# Or via pixi tasks
pixi run sync-plans
```

### Commands

| Command | Purpose |
|---------|---------|
| `sync-plans` | Sync Claude Code plans from configured sources |
| `find-broken-links` | Find broken wiki links |
| `flag-stale` | Flag stale tech articles for review |
| `markitdown` | Convert documents to Markdown |
| `generate-claude-md` | Regenerate this CLAUDE.md from vault.yaml |

### Configuration

All settings in `vault.yaml` at the vault root.
Plan sources configured in: `{cfg['paths']['plans_config']}`
"""

    output_path = VAULT_ROOT / "CLAUDE.md"
    output_path.write_text(content, encoding="utf-8")
    console.print(f"[green]Generated CLAUDE.md ({len(content)} bytes)[/green]")
