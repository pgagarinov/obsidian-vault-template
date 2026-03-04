"""Convert documents (PDF, Word, PowerPoint, Excel) to Markdown using markitdown."""

from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table

from vault_tools.config import VAULT_ROOT, get_convert_docs_config

console = Console()

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls"}


def _should_skip_path(path: Path) -> bool:
    """Skip hidden dirs, configured skip components, and Word temp files."""
    skip_components = set(get_convert_docs_config()["skip_components"])
    for part in path.relative_to(VAULT_ROOT).parts:
        if part.startswith(".") or part in skip_components:
            return True
    if path.name.startswith("~$"):
        return True
    return False


def run(dry_run: bool = False) -> None:
    """Convert supported documents to sibling Markdown files."""
    from markitdown import MarkItDown

    mode = "[yellow]DRY RUN[/yellow] " if dry_run else ""
    console.print(f"[bold]{mode}Scanning vault for convertible documents...[/bold]\n")

    converter = MarkItDown()
    converted: list[str] = []
    skipped: list[str] = []
    errors: list[tuple[str, str]] = []

    for ext in sorted(SUPPORTED_EXTENSIONS):
        for source in sorted(VAULT_ROOT.rglob(f"*{ext}")):
            if _should_skip_path(source):
                continue

            rel = str(source.relative_to(VAULT_ROOT))
            md_path = source.with_suffix(".md")

            if md_path.exists():
                skipped.append(rel)
                continue

            if dry_run:
                console.print(f"  [cyan]Would convert:[/cyan] {rel}")
                converted.append(rel)
                continue

            try:
                result = converter.convert(str(source))
                today = datetime.now().strftime("%Y%m%d")
                frontmatter = (
                    "---\n"
                    f"date: {today}\n"
                    "tags:\n"
                    "  - converted\n"
                    f'source: "[[{source.name}]]"\n'
                    "---\n\n"
                )
                md_path.write_text(frontmatter + result.text_content, encoding="utf-8")
                console.print(f"  [green]Converted:[/green] {rel}")
                converted.append(rel)
            except Exception as e:
                console.print(f"  [red]Error:[/red] {rel} — {e}")
                errors.append((rel, str(e)))

    # Summary
    console.print(f"\n[bold]=== SUMMARY ===[/bold]")
    table = Table(show_header=False, box=None)
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")
    table.add_row("Converted", f"[green]{len(converted)}[/green]" if converted else "0")
    table.add_row("Skipped (already exists)", str(len(skipped)))
    table.add_row("Errors", f"[red]{len(errors)}[/red]" if errors else "0")
    console.print(table)

    if errors:
        console.print("\n[bold red]Errors:[/bold red]")
        for path, err in errors:
            console.print(f"  {path}: [dim]{err}[/dim]")
