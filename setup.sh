#!/usr/bin/env bash
set -euo pipefail

echo "========================================="
echo "  Obsidian Vault Template Setup"
echo "========================================="
echo

# Check prerequisites
if ! command -v pixi &> /dev/null; then
    echo "ERROR: pixi is not installed."
    echo "Install it from: https://pixi.sh"
    exit 1
fi

# Ask vault name
read -rp "Enter your vault name [My Knowledge Vault]: " vault_name
vault_name="${vault_name:-My Knowledge Vault}"

# Update vault.yaml
if [[ -f vault.yaml ]]; then
    if command -v sed &> /dev/null; then
        sed -i.bak "s/name: \"My Knowledge Vault\"/name: \"${vault_name}\"/" vault.yaml
        rm -f vault.yaml.bak
        echo "Updated vault.yaml with vault name: ${vault_name}"
    fi
fi

# Install dependencies
echo
echo "Installing Python dependencies with pixi..."
pixi install

# Generate CLAUDE.md
echo
echo "Generating CLAUDE.md..."
pixi run generate-claude-md

echo
echo "========================================="
echo "  Setup Complete!"
echo "========================================="
echo
echo "Next steps:"
echo "  1. Open this folder in Obsidian"
echo "  2. Enable community plugins when prompted"
echo "  3. Install listed plugins: obsidian-git, dataview, homepage, obsidian-admonition"
echo "  4. Configure git remote: git remote add origin <your-repo-url>"
echo "  5. (Optional) Install GSD in Claude Code: run /gsd:update"
echo
echo "Vault tools available via:"
echo "  pixi run vault-tools --help"
echo
