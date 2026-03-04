---
date: 20250101
status: MOC
tags:
  - dashboard
---

# Vault Dashboard

Central command center for your knowledge vault.

---

## Quick Navigation

### Main Areas
- [[000 Zettelkasten/|Zettelkasten]] - Core knowledge
- [[010 Projects/|Projects]] - Active projects
- [[020 Tools/|Tools]] - Vault tooling
- [[030 AI/|AI]] - AI tools & research
- [[040 Personal/|Personal]] - Personal notes
- [[050 Work/|Work]] - Work notes
- [[060 Tech Notes/|Tech Notes]] - Technical knowledge base
- [[070 Anki/|Anki]] - Study materials
- [[080 References/|References]] - Reference materials
- [[999 Archive/|Archive]] - Archived notes

---

## Recently Modified (Last 14 Days)

```dataview
TABLE file.mtime as "Modified"
FROM ""
WHERE file.mtime >= date(today) - dur(14 days)
SORT file.mtime DESC
LIMIT 20
```

---

## Orphan Notes (No Links In or Out)

Notes that are disconnected from your knowledge graph:

```dataview
TABLE file.folder as "Location"
FROM ""
WHERE length(file.inlinks) = 0 AND length(file.outlinks) = 0
AND !contains(file.path, "Files/")
AND !contains(file.path, "Templates/")
AND !contains(file.path, ".obsidian/")
SORT file.folder ASC
```

---

## Stale Notes (Not Modified in 90+ Days)

Notes that might need review or archiving:

```dataview
TABLE file.mtime as "Last Modified", file.folder as "Location"
FROM ""
WHERE file.mtime <= date(today) - dur(90 days)
AND !contains(file.path, "Files/")
AND !contains(file.path, "Templates/")
SORT file.mtime ASC
LIMIT 30
```

---

## Stub Notes (Need Development)

Notes under 500 characters that may need expansion or deletion:

```dataview
TABLE length(file.content) as "Size", file.folder as "Location"
FROM ""
WHERE length(file.content) < 500
AND !contains(file.path, "Templates/")
AND !contains(file.path, "Files/")
AND !contains(file.path, ".obsidian/")
SORT length(file.content) ASC
LIMIT 50
```

---

## Notes by Status

### Seedlings (Ideas in Development)
```dataview
LIST
FROM #seedling
LIMIT 15
```

### MOCs (Maps of Content)
```dataview
LIST
FROM #MOC
SORT file.name ASC
```

### Tech Notes
```dataview
LIST
FROM #tech-note
SORT file.mtime DESC
LIMIT 15
```

### Reference Notes
```dataview
LIST
FROM #ref-note
SORT file.mtime DESC
LIMIT 15
```

---

## Vault Statistics

```dataviewjs
let notes = dv.pages()
let folders = new Set(notes.map(n => n.file.folder))
let tags = new Set()
notes.forEach(n => {
    if (n.file.tags) {
        n.file.tags.forEach(t => tags.add(t))
    }
})

dv.paragraph(`**Total Notes:** ${notes.length}`)
dv.paragraph(`**Folders:** ${folders.size}`)
dv.paragraph(`**Unique Tags:** ${tags.size}`)
```

---

## Quick Actions

- **Archive completed projects:** Move to [[999 Archive/]]
- **Review orphan notes:** Connect them to your knowledge graph
- **Process stale notes:** Update, archive, or delete

---

## Note Triage Workflow

When reviewing stubs/orphans, decide:
- **Develop** - Add content, link to MOC, add topical tags
- **Merge** - Combine with related note, add alias
- **Archive** - Move to [[999 Archive/]]
- **Delete** - Remove if truly abandoned

---

## Recommended Frontmatter Format

For consistency across your vault, use this YAML structure:

```yaml
---
date: YYYYMMDD
status: seedling | growing | evergreen
tags: [topic1, topic2]
---
```

Status progression:
- `seedling` - New idea, needs development
- `growing` - Being actively developed
- `evergreen` - Mature, well-developed note
