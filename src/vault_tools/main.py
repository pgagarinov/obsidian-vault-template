"""Vault Tools CLI - utilities for Obsidian vault management."""

import typer
from rich.console import Console

from vault_tools.commands import convert_docs, find_broken_links, flag_stale, generate_claude_md, sync_plans

console = Console()

cli = typer.Typer(
    name="vault-tools",
    help="CLI utilities for Obsidian vault management",
    no_args_is_help=True,
)


@cli.command("sync-plans")
def cmd_sync_plans(
    dry_run: bool = typer.Option(False, "--dry-run", "-n", help="Show what would be imported"),
) -> None:
    """Sync Claude Code plans from configured sources."""
    sync_plans.run(dry_run=dry_run)


@cli.command("find-broken-links")
def cmd_find_broken_links(
    limit: int = typer.Option(50, "--limit", "-l", help="Max files to show"),
) -> None:
    """Find broken wiki links in the vault."""
    find_broken_links.run(limit=limit)


@cli.command("flag-stale")
def cmd_flag_stale(
    dry_run: bool = typer.Option(False, "--dry-run", "-n", help="Preview without modifying files"),
) -> None:
    """Flag stale tech articles with needs-review: true in frontmatter."""
    flag_stale.run(dry_run=dry_run)


@cli.command("markitdown")
def cmd_markitdown(
    dry_run: bool = typer.Option(False, "--dry-run", "-n", help="Preview without converting"),
) -> None:
    """Convert documents (PDF, Word, PowerPoint, Excel) to Markdown using markitdown."""
    convert_docs.run(dry_run=dry_run)


@cli.command("generate-claude-md")
def cmd_generate_claude_md() -> None:
    """Generate CLAUDE.md from vault.yaml configuration."""
    generate_claude_md.run()


@cli.command("standardize-frontmatter")
def cmd_standardize_frontmatter() -> None:
    """Standardize YAML frontmatter across notes."""
    console.print("[yellow]Not yet implemented[/yellow]")


if __name__ == "__main__":
    cli()
