"""Find broken [[WikiLinks]] in the Obsidian vault."""

import re
from collections import defaultdict
from pathlib import Path

from rich.console import Console
from rich.table import Table

from vault_tools.config import VAULT_ROOT, get_broken_links_config

console = Console()


def find_all_notes() -> set[str]:
    """Build a set of all note names (without .md extension)."""
    skip_folders = get_broken_links_config()["skip_folders"]
    notes = set()
    for md_file in VAULT_ROOT.rglob("*.md"):
        path_str = str(md_file)
        if any(f"/{skip}/" in path_str or path_str.endswith(f"/{skip}") for skip in skip_folders):
            continue
        notes.add(md_file.stem)
    return notes


def find_links_in_file(file_path: Path) -> list[str]:
    """Extract all [[WikiLinks]] from a file."""
    try:
        content = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IOError):
        return []

    # Match [[link]] or [[link|alias]] - extract the link part
    pattern = r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]"
    links = re.findall(pattern, content)

    # Clean up links (remove anchors like #heading)
    cleaned = []
    for link in links:
        link = link.split("#")[0].strip()
        if link:
            cleaned.append(link)

    return cleaned


def run(limit: int = 50) -> None:
    """Find and report broken wiki links."""
    skip_folders = get_broken_links_config()["skip_folders"]

    console.print("[bold]Scanning vault for broken links...[/bold]\n")

    # Build index of all notes
    all_notes = find_all_notes()
    console.print(f"Found [cyan]{len(all_notes)}[/cyan] notes in vault\n")

    # Scan all files for links
    broken_links: dict[str, list[str]] = defaultdict(list)
    total_links = 0
    total_broken = 0

    for md_file in VAULT_ROOT.rglob("*.md"):
        path_str = str(md_file)
        if any(f"/{skip}/" in path_str or path_str.endswith(f"/{skip}") for skip in skip_folders):
            continue

        links = find_links_in_file(md_file)
        total_links += len(links)

        for link in links:
            if link not in all_notes:
                broken_links[str(md_file.relative_to(VAULT_ROOT))].append(link)
                total_broken += 1

    # Report results
    if broken_links:
        console.print("[bold red]=== BROKEN LINKS FOUND ===[/bold red]\n")
        console.print(f"Total links scanned: {total_links}")
        console.print(f"Broken links: [red]{total_broken}[/red]")
        console.print(f"Files with broken links: [yellow]{len(broken_links)}[/yellow]\n")

        # Sort by number of broken links
        sorted_files = sorted(broken_links.items(), key=lambda x: len(x[1]), reverse=True)

        for file_path, links in sorted_files[:limit]:
            console.print(f"\n[bold]{file_path}[/bold] ([red]{len(links)}[/red] broken):")
            for link in links[:10]:
                console.print(f"  [dim]-[/dim] [[{link}]]")
            if len(links) > 10:
                console.print(f"  [dim]... and {len(links) - 10} more[/dim]")

        if len(sorted_files) > limit:
            console.print(f"\n[dim]... and {len(sorted_files) - limit} more files with broken links[/dim]")
    else:
        console.print("[bold green]=== NO BROKEN LINKS FOUND ===[/bold green]")
        console.print(f"Scanned {total_links} links across vault")

    # Summary table
    console.print("\n[bold]=== SUMMARY ===[/bold]")
    table = Table(show_header=False, box=None)
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")
    table.add_row("Total notes", str(len(all_notes)))
    table.add_row("Total links", str(total_links))
    table.add_row("Broken links", f"[red]{total_broken}[/red]" if total_broken else "0")
    if total_links:
        validity = 100 * (total_links - total_broken) / total_links
        color = "green" if validity > 95 else "yellow" if validity > 80 else "red"
        table.add_row("Link validity", f"[{color}]{validity:.1f}%[/{color}]")
    console.print(table)
