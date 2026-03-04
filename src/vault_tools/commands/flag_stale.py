"""Flag stale tech articles with needs-review: true in frontmatter."""

import re
from datetime import datetime, timedelta
from pathlib import Path

from rich.console import Console
from rich.table import Table

from vault_tools.config import VAULT_ROOT, get_stale_config, get_tech_notes_dir

console = Console()


def _classify_domain(file_path: Path, tech_notes_dir: Path, stale_cfg: dict) -> str | None:
    """Classify a file as 'fast' or 'stable'. Returns None if it should be skipped."""
    skip_folders = set(stale_cfg["skip_folders"])
    fast_subfolders = set(stale_cfg["fast_moving_subfolders"])
    fast_keywords = set(stale_cfg["fast_moving_keywords"])

    rel = file_path.relative_to(tech_notes_dir)
    parts = rel.parts

    # Skip excluded folders
    if parts[0] in skip_folders:
        return None

    # Subfolder-based classification
    if len(parts) > 1 and parts[0] in fast_subfolders:
        return "fast"

    # Root-level files: check filename and tags
    stem_lower = file_path.stem.lower()
    if any(kw in stem_lower for kw in fast_keywords):
        return "fast"

    # Check tags in frontmatter
    try:
        text = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IOError):
        return "stable"

    tag_matches = re.findall(r"^\s+-\s+(\S+)", text[:2000], re.MULTILINE)
    for tag in tag_matches:
        if any(kw in tag.lower() for kw in fast_keywords):
            return "fast"

    return "stable"


def _parse_date(file_path: Path) -> int | None:
    """Extract the date field from frontmatter. Returns YYYYMMDD int or None."""
    try:
        text = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IOError):
        return None

    if not text.startswith("---"):
        return None

    end = text.find("---", 3)
    if end == -1:
        return None

    frontmatter = text[3:end]
    match = re.search(r"^date:\s*(\d{8})\s*$", frontmatter, re.MULTILINE)
    if not match:
        return None

    return int(match.group(1))


def _has_needs_review(file_path: Path) -> bool:
    """Check if file already has needs-review: true."""
    try:
        text = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IOError):
        return False
    return "needs-review: true" in text


def _add_needs_review(file_path: Path, dry_run: bool) -> bool:
    """Insert needs-review: true after the status: line. Returns True if modified."""
    try:
        text = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IOError):
        return False

    lines = text.split("\n")
    insert_idx = None

    # Find the status: line within frontmatter
    in_frontmatter = False
    for i, line in enumerate(lines):
        if i == 0 and line.strip() == "---":
            in_frontmatter = True
            continue
        if in_frontmatter and line.strip() == "---":
            # If no status: found, insert before closing ---
            if insert_idx is None:
                insert_idx = i
            break
        if in_frontmatter and line.startswith("status:"):
            insert_idx = i + 1
            break

    if insert_idx is None:
        return False

    lines.insert(insert_idx, "needs-review: true")

    if not dry_run:
        file_path.write_text("\n".join(lines), encoding="utf-8")

    return True


def run(dry_run: bool = False) -> None:
    """Flag stale tech articles with needs-review: true."""
    stale_cfg = get_stale_config()
    tech_notes_dir = get_tech_notes_dir()
    thresholds = stale_cfg["thresholds"]

    today = datetime.now()
    cutoff_fast = int((today - timedelta(days=thresholds["fast_days"])).strftime("%Y%m%d"))
    cutoff_stable = int((today - timedelta(days=thresholds["stable_days"])).strftime("%Y%m%d"))

    tech_notes_name = tech_notes_dir.name
    mode = "[yellow]DRY RUN[/yellow] " if dry_run else ""
    console.print(f"[bold]{mode}Scanning {tech_notes_name}/ for stale articles...[/bold]\n")
    console.print(f"  Fast-moving cutoff: [cyan]{cutoff_fast}[/cyan] (>{thresholds['fast_days']} days)")
    console.print(f"  Stable cutoff:      [cyan]{cutoff_stable}[/cyan] (>{thresholds['stable_days']} days)\n")

    if not tech_notes_dir.exists():
        console.print(f"[red]{tech_notes_name}/ directory not found![/red]")
        return

    flagged: list[tuple[str, str, str, str]] = []  # (path, domain, date, reason)
    skipped_already = 0
    skipped_fresh = 0
    total_scanned = 0

    for md_file in sorted(tech_notes_dir.rglob("*.md")):
        domain = _classify_domain(md_file, tech_notes_dir, stale_cfg)
        if domain is None:
            continue

        total_scanned += 1

        if _has_needs_review(md_file):
            skipped_already += 1
            continue

        date_val = _parse_date(md_file)
        rel_path = str(md_file.relative_to(VAULT_ROOT))

        if date_val is None:
            # Missing or unparseable date - always flag
            if _add_needs_review(md_file, dry_run):
                flagged.append((rel_path, domain, "missing", "no valid date"))
            continue

        # Check for template placeholder
        date_str = str(date_val)
        if date_str == "YYYYMMDD" or len(date_str) != 8:
            if _add_needs_review(md_file, dry_run):
                flagged.append((rel_path, domain, date_str, "template date"))
            continue

        cutoff = cutoff_fast if domain == "fast" else cutoff_stable
        if date_val < cutoff:
            age_days = (today - datetime.strptime(str(date_val), "%Y%m%d")).days
            age_months = age_days // 30
            if _add_needs_review(md_file, dry_run):
                flagged.append((rel_path, domain, date_str, f"{age_months}mo old"))
        else:
            skipped_fresh += 1

    # Results
    if flagged:
        console.print(f"[bold red]Flagged {len(flagged)} articles:[/bold red]\n")
        for path, domain, date, reason in flagged:
            domain_tag = f"[magenta]{domain}[/magenta]" if domain == "fast" else f"[blue]{domain}[/blue]"
            console.print(f"  {domain_tag} {path}  [dim]({reason}, date={date})[/dim]")
    else:
        console.print("[bold green]No stale articles found![/bold green]")

    # Summary table
    console.print(f"\n[bold]=== SUMMARY ===[/bold]")
    table = Table(show_header=False, box=None)
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")
    table.add_row("Total scanned", str(total_scanned))
    table.add_row("Flagged", f"[red]{len(flagged)}[/red]" if flagged else "0")
    table.add_row("Already flagged", str(skipped_already))
    table.add_row("Fresh (not stale)", str(skipped_fresh))
    console.print(table)
