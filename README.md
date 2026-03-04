# Obsidian Vault Template

A batteries-included template for Obsidian vaults with Claude Code integration, vault maintenance CLI, and MCP servers pre-configured.

## What's Included

| Component | Description |
|-----------|-------------|
| **vault-tools CLI** | Python CLI for vault maintenance (broken links, stale detection, plan sync, doc conversion) |
| **Claude Code config** | `.claude/` settings + markitdown skill |
| **MCP servers** | QMD (local search), Context7 (docs), Grep (code search) |
| **Obsidian config** | Core + community plugin configs (obsidian-git, dataview, homepage, admonition) |
| **Templates** | Core (Zettel, Tech Note, MOC, Seedling, Reference) + Optional (YouTube, DevOps) |
| **Dashboard** | Dataview-powered vault dashboard with orphans, stale notes, stats |
| **Folder structure** | Numbered scheme (000-999) with Zettelkasten, Projects, Tech Notes, etc. |
| **vault.yaml** | Single config file — all tools read from it |

## Quick Start

### Prerequisites

- [pixi](https://pixi.sh) (Python package manager)
- [Obsidian](https://obsidian.md)
- [Claude Code](https://claude.ai/code) (optional, for AI integration)
- Git with LFS (`git lfs install`)

### Setup

```bash
# Clone or use as GitHub template
gh repo create my-vault --template pgagarinov/obsidian-vault-template --clone
cd my-vault

# Run interactive setup
./setup.sh
```

The setup script will:
1. Ask for your vault name
2. Install Python dependencies via pixi
3. Generate `CLAUDE.md` from your config

### Open in Obsidian

1. Open Obsidian → "Open folder as vault" → select this directory
2. Enable community plugins when prompted
3. Install the listed plugins: **obsidian-git**, **dataview**, **homepage**, **obsidian-admonition**

## Folder Structure

```
000 Zettelkasten/    # Atomic notes, ideas, concepts
010 Projects/        # Active project notes
020 Tools/           # Vault tooling documentation
030 AI/              # AI tools, MCP servers, LLM research
040 Personal/        # Personal notes
050 Work/            # Work-related notes
060 Tech Notes/      # Technical knowledge base
070 Anki/            # Flashcard content
080 References/      # Reference materials
999 Archive/         # Archived notes
Files/               # Attachments (images, PDFs, etc.)
Templates/           # Note templates
```

Folder names are configurable in `vault.yaml`.

## Configuration

All settings live in `vault.yaml` at the vault root:

```yaml
vault:
  name: "My Knowledge Vault"

folders:
  zettelkasten: "000 Zettelkasten"
  tech_notes: "060 Tech Notes"
  # ... customize folder names

stale:
  thresholds:
    fast_days: 183     # Flag fast-moving tech after 6 months
    stable_days: 365   # Flag stable content after 12 months

broken_links:
  skip_folders: [".obsidian", ".git", "src", ".pixi"]
```

After changing `vault.yaml`, regenerate `CLAUDE.md`:

```bash
pixi run generate-claude-md
```

## Vault Tools CLI

```bash
pixi run vault-tools --help
```

| Command | Description |
|---------|-------------|
| `find-broken-links` | Find broken `[[WikiLinks]]` in the vault |
| `flag-stale` | Flag old tech articles with `needs-review: true` |
| `sync-plans` | Import Claude Code plans from local/remote sources |
| `markitdown` | Convert PDF, Word, PowerPoint, Excel to Markdown |
| `generate-claude-md` | Regenerate CLAUDE.md from vault.yaml |

### Shortcuts

```bash
pixi run links           # find-broken-links
pixi run flag-stale      # flag-stale --dry-run
pixi run sync            # sync-plans
```

## Claude Code Integration

### MCP Servers

Pre-configured in `.mcp.json`:
- **QMD** — Local semantic search over your vault (requires [qmd](https://github.com/pgagarinov/qmd))
- **Context7** — Query up-to-date library documentation
- **Grep** — Search public GitHub code examples

### GSD Workflow (Optional)

To install the GSD (Get Stuff Done) workflow system:

1. Open Claude Code in this vault
2. Run `/gsd:update`

This adds hooks and skills for structured project management.

## Templates

### Core (in `Templates/core/`)

| Template | Use For |
|----------|---------|
| Zettel idea | Atomic knowledge notes |
| Tech note | Technical tutorials and how-tos |
| MOC | Maps of Content (index notes) |
| Seedling | Ideas in early development |
| Reference note | External content references |

### Optional (in `Templates/optional/`)

| Template | Use For |
|----------|---------|
| YouTube Video | Video production tracking |
| DevOps Course Video | Course video production |

Use `Cmd+R` (configured hotkey) to insert a template.

## License

MIT
