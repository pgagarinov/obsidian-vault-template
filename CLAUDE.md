# Obsidian Vault Structure Map

This document helps Claude Code understand where to find and place documents in this vault.

---

## Vault Root Structure

```
My Knowledge Vault/
├── 000 Zettelkasten/              # Atomic notes, ideas, concepts (Zettelkasten method)
├── 010 Projects/                  # Project notes and active work
├── 020 Tools/                     # Tooling built around this Obsidian vault
├── 030 AI/                        # AI tools, MCP servers, LLM ecosystem
├── 040 Personal/                  # Personal life notes
├── 050 Work/                      # Work-related notes organized by company/project
├── 060 Tech Notes/                # Technical knowledge base
├── 070 Anki/                      # Anki flashcard content
├── 080 References/                # Reference materials and external content
├── 999 Archive/                   # Archived/deprecated notes
├── Files/                         # Attachments (images, PDFs, etc.)
├── Templates/                     # Obsidian templates
├── src/vault_tools/              # Python package for vault maintenance (pixi-managed)
└── Vault Dashboard.md         # Main dashboard
```

---

## Folder Purposes and Placement Rules

### 000 Zettelkasten/
**Purpose:** Atomic notes, ideas, concepts (Zettelkasten method)
**Place here:** Ideas, concepts, observations that can stand alone and be linked

### 010 Projects/
**Purpose:** Project notes and active work
**Place here:** Active project documentation, research, production notes

### 020 Tools/
**Purpose:** Tooling built around this Obsidian vault
**Place here:** Articles about tools built, configured, or evaluated for use with the vault

### 030 AI/
**Purpose:** AI tools, MCP servers, LLM ecosystem
**Place here:** AI tool evaluations, MCP server notes, LLM research, AI integration guides

### 040 Personal/
**Purpose:** Personal life notes
**Place here:** Personal notes organized by category

### 050 Work/
**Purpose:** Work-related notes organized by company/project
**Place here:** Work project documentation

### 060 Tech Notes/
**Purpose:** Technical knowledge base
**Place here:** Tutorials, how-tos, technical references

### 070 Anki/
**Purpose:** Anki flashcard content
**Place here:** Flashcard decks and study materials

### 080 References/
**Purpose:** Reference materials and external content
**Place here:** Zotero exports, citations, reference notes

### 999 Archive/
**Purpose:** Archived/deprecated notes
**Place here:** Completed or deprecated notes moved here for archival

### Files/
**Purpose:** Attachments (images, PDFs, etc.)
**Place here:** Binary files referenced by notes

### Templates/
**Purpose:** Obsidian templates
**Place here:** Note templates for quick creation

---

## Quick Placement Guide

| Content Type | Place In |
|--------------|----------|
| Claude Code plan | `060 Tech Notes/Claude Code Plans/` |
| Claude Code prompt/requirements | `060 Tech Notes/Claude Code Prompts/` |
| Technical how-to | `060 Tech Notes/` (root or relevant subfolder) |
| Obsidian tooling (vault-tools, MCP configs) | `020 Tools/` |
| AI tools, MCP servers, LLM research | `030 AI/` |
| Personal life notes | `040 Personal/` |
| Work project notes | `050 Work/` |
| Standalone idea/concept | `000 Zettelkasten/` |
| Image/PDF attachment | `Files/` |
| Archived content | `999 Archive/` |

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
Plan sources configured in: `060 Tech Notes/Claude Code Plans/plan-sources.json`
