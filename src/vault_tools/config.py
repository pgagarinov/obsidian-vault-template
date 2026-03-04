"""Configuration and paths for vault tools.

Reads from vault.yaml at the vault root. Falls back to sensible defaults
so the CLI works even without vault.yaml present.
"""

from pathlib import Path

import yaml

# Vault root is 2 levels up from src/vault_tools/
VAULT_ROOT = Path(__file__).parent.parent.parent

_DEFAULTS = {
    "vault": {"name": "My Knowledge Vault"},
    "folders": {
        "zettelkasten": "000 Zettelkasten",
        "projects": "010 Projects",
        "tools": "020 Tools",
        "ai": "030 AI",
        "personal": "040 Personal",
        "work": "050 Work",
        "tech_notes": "060 Tech Notes",
        "anki": "070 Anki",
        "references": "080 References",
        "archive": "999 Archive",
        "attachments": "Files",
        "templates": "Templates",
    },
    "paths": {
        "plans_dir": "060 Tech Notes/Claude Code Plans",
        "plans_config": "060 Tech Notes/Claude Code Plans/plan-sources.json",
        "tech_notes_dir": "060 Tech Notes",
    },
    "stale": {
        "skip_folders": ["Claude Code Plans", "Claude Code Prompts"],
        "fast_moving_subfolders": ["AI", "AWS", "ML", "Python"],
        "fast_moving_keywords": ["aws", "ai", "llm", "ml", "python", "docker", "kubernetes"],
        "thresholds": {"fast_days": 183, "stable_days": 365},
    },
    "broken_links": {
        "skip_folders": [".obsidian", ".git", "src", ".pixi"],
    },
    "convert_docs": {
        "skip_components": ["node_modules"],
    },
}

_config: dict | None = None


def _deep_merge(base: dict, override: dict) -> dict:
    """Merge override into base recursively."""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_config() -> dict:
    """Load config from vault.yaml, falling back to defaults."""
    global _config
    if _config is not None:
        return _config

    config_path = VAULT_ROOT / "vault.yaml"
    if config_path.exists():
        with open(config_path) as f:
            user_config = yaml.safe_load(f) or {}
        _config = _deep_merge(_DEFAULTS, user_config)
    else:
        _config = _DEFAULTS.copy()

    return _config


def get_plans_dir() -> Path:
    """Get the plans directory path."""
    cfg = load_config()
    return VAULT_ROOT / cfg["paths"]["plans_dir"]


def get_plans_config() -> Path:
    """Get the plan-sources.json path."""
    cfg = load_config()
    return VAULT_ROOT / cfg["paths"]["plans_config"]


def get_tech_notes_dir() -> Path:
    """Get the tech notes directory path."""
    cfg = load_config()
    return VAULT_ROOT / cfg["paths"]["tech_notes_dir"]


def get_folders() -> dict[str, str]:
    """Get the folder name mapping."""
    cfg = load_config()
    return cfg["folders"]


def get_stale_config() -> dict:
    """Get the stale detection configuration."""
    cfg = load_config()
    return cfg["stale"]


def get_broken_links_config() -> dict:
    """Get the broken links configuration."""
    cfg = load_config()
    return cfg["broken_links"]


def get_convert_docs_config() -> dict:
    """Get the document conversion configuration."""
    cfg = load_config()
    return cfg["convert_docs"]
