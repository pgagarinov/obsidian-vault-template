"""Sync Claude Code plans from configured sources to Obsidian vault."""

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

import typer
from rich.console import Console

from vault_tools.config import get_plans_config, get_plans_dir

console = Console()


def load_config() -> dict:
    """Load plan sources configuration."""
    plans_config = get_plans_config()
    with open(plans_config) as f:
        return json.load(f)


def get_imported_sources() -> set[str]:
    """Get set of already-imported source paths."""
    plans_dir = get_plans_dir()
    sources = set()
    for md_file in plans_dir.rglob("*.md"):
        try:
            content = md_file.read_text(encoding="utf-8")
            match = re.search(r"^source:\s*(.+)$", content, re.MULTILINE)
            if match:
                src = match.group(1).strip()
                sources.add(Path(src.split(":")[-1]).name)
        except Exception:
            pass
    return sources


def list_local_plans(path: str) -> list[tuple[str, float]]:
    """List plan files from local path with mtimes."""
    expanded = Path(path).expanduser()
    if not expanded.exists():
        return []
    return [(str(f), f.stat().st_mtime) for f in expanded.glob("*.md")]


def list_remote_plans(host: str, path: str) -> list[tuple[str, float]]:
    """List plan files from remote host with mtimes."""
    try:
        result = subprocess.run(
            ["ssh", host, f"stat -f '%m %N' {path}/*.md 2>/dev/null"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        plans = []
        for line in result.stdout.strip().split("\n"):
            if line:
                parts = line.split(" ", 1)
                if len(parts) == 2:
                    mtime, filepath = parts
                    plans.append((filepath, float(mtime)))
        return plans
    except Exception as e:
        console.print(f"  [yellow]Warning: Could not connect to {host}: {e}[/yellow]")
        return []


def fetch_remote_file(host: str, path: str) -> str:
    """Fetch file content from remote host."""
    result = subprocess.run(
        ["ssh", host, f"cat '{path}'"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result.stdout


def extract_title(content: str, filename: str) -> str:
    """Extract title from first H1 heading or clean filename."""
    match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    if match:
        title = match.group(1).strip()
        if title.lower().startswith("plan:"):
            title = title[5:].strip()
        return title
    name = Path(filename).stem
    words = name.replace("-", " ").split()
    return " ".join(word.capitalize() for word in words)


def classify_project(content: str, config: dict) -> tuple[str, str | None]:
    """Classify content into project and sub-project."""
    content_lower = content.lower()
    classification = config.get("classification", {})

    for project, settings in classification.items():
        keywords = settings.get("keywords", [])
        for keyword in keywords:
            if keyword.lower() in content_lower or keyword in content:
                subprojects = settings.get("subprojects", {})
                for subproj, sub_keywords in subprojects.items():
                    for sub_kw in sub_keywords:
                        if sub_kw.lower() in content_lower or sub_kw in content:
                            return project, subproj
                return project, None

    return "General", None


def sanitize_filename(title: str) -> str:
    """Sanitize title for use as filename."""
    sanitized = re.sub(r'[<>:"/\\|?*]', "-", title)
    sanitized = re.sub(r"-+", "-", sanitized)
    sanitized = sanitized.strip("-").strip()
    if len(sanitized) > 100:
        sanitized = sanitized[:100].rsplit(" ", 1)[0]
    return sanitized


def import_plan(
    content: str,
    filename: str,
    mtime: float,
    source_ref: str,
    profile: str,
    config: dict,
    dry_run: bool = False,
) -> tuple[str, str] | None:
    """Import a single plan file."""
    plans_dir = get_plans_dir()

    if not content.strip():
        return None

    dt = datetime.fromtimestamp(mtime)
    date_str = dt.strftime("%Y%m%d")
    date_prefix = dt.strftime("%Y-%m-%d")

    title = extract_title(content, filename)
    main_project, sub_project = classify_project(content, config)
    clean_filename = sanitize_filename(title)

    if sub_project:
        folder = plans_dir / main_project / sub_project
    else:
        folder = plans_dir / main_project

    target_path = folder / f"{date_prefix} {clean_filename}.md"

    counter = 1
    original = clean_filename
    while target_path.exists():
        counter += 1
        target_path = folder / f"{date_prefix} {original} ({counter}).md"

    tags = ["claude-code-plan"]
    if main_project != "General":
        tags.append(main_project.lower())

    frontmatter = f"""---
date: {date_str}
status: tech-note
tags:
"""
    for tag in tags:
        frontmatter += f"  - {tag}\n"
    frontmatter += f"source: {source_ref}\n"
    frontmatter += f"profile: {profile}\n"
    frontmatter += "---\n\n"

    content_clean = re.sub(r"^#\s+.+\n", "", content, count=1).lstrip("\n")
    new_content = frontmatter
    new_content += f"# {title}\n\n"
    new_content += f"Source plan: `{source_ref}`\n\n"
    new_content += "---\n\n"
    new_content += content_clean

    folder_key = f"{main_project}/{sub_project}" if sub_project else main_project

    if not dry_run:
        folder.mkdir(parents=True, exist_ok=True)
        target_path.write_text(new_content, encoding="utf-8")

    return (target_path.name, folder_key)


def run(dry_run: bool = False) -> None:
    """Run the sync process."""
    plans_dir = get_plans_dir()

    console.print("[bold]Loading configuration...[/bold]")
    config = load_config()

    console.print("[bold]Checking already imported plans...[/bold]")
    imported = get_imported_sources()
    console.print(f"  Found {len(imported)} already imported")

    new_plans = []
    skipped = []

    console.print("\n[bold]Scanning local sources...[/bold]")
    for source in config.get("local", []):
        path = source["path"]
        profile = source["profile"]
        console.print(f"  {path} ({profile})")

        for filepath, mtime in list_local_plans(path):
            filename = Path(filepath).name
            if filename in imported:
                skipped.append((filename, "already imported"))
                continue

            content = Path(filepath).read_text(encoding="utf-8")
            source_ref = f"~/{Path(path).name}/plans/{filename}"
            result = import_plan(content, filename, mtime, source_ref, profile, config, dry_run)
            if result:
                new_plans.append((filename, result[0], result[1]))

    console.print("\n[bold]Scanning remote sources...[/bold]")
    for source in config.get("remote", []):
        host = source["host"]
        path = source["path"]
        profile = source["profile"]
        console.print(f"  {host}:{path} ({profile})")

        for filepath, mtime in list_remote_plans(host, path):
            filename = Path(filepath).name
            if filename in imported:
                skipped.append((filename, "already imported"))
                continue

            content = fetch_remote_file(host, filepath)
            source_ref = f"{host}:{path}/{filename}"
            result = import_plan(content, filename, mtime, source_ref, profile, config, dry_run)
            if result:
                new_plans.append((filename, result[0], result[1]))

    console.print("\n" + "=" * 60)
    title = "SYNC SUMMARY" + (" (DRY RUN)" if dry_run else "")
    console.print(f"[bold]{title}[/bold]")
    console.print("=" * 60)
    console.print(f"\nNew plans: [green]{len(new_plans)}[/green]")
    console.print(f"Skipped: [dim]{len(skipped)}[/dim]")

    if new_plans:
        console.print("\n[bold]--- Imported ---[/bold]")
        for src, dst, folder in sorted(new_plans, key=lambda x: x[1]):
            console.print(f"  {src} -> [cyan]{folder}/{dst}[/cyan]")

    if not new_plans:
        console.print("\n[green]All plans are up to date![/green]")
