#!/usr/bin/env bash
# Global installer for Context Engineer Por (Universal Agent Engine)
# Symlinks sovereign-gate and this skill into all harness skill directories (never copies stale duplicates).
set -euo pipefail

SKILL_NAME="context-engineer-por"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing $SKILL_NAME globally from $SOURCE_DIR..."

# 1. Symlink sovereign-gate CLI command into ~/.local/bin
mkdir -p "$HOME/.local/bin"
GATE_SCRIPT="$SOURCE_DIR/scripts/sovereign_gate.sh"
chmod +x "$GATE_SCRIPT"
ln -sfn "$GATE_SCRIPT" "$HOME/.local/bin/sovereign-gate"
echo "  OK sovereign-gate -> ~/.local/bin/sovereign-gate"

# 2. Symlink skill into all existing harness skill directories (aligned with ~/.agent-profile)
TARGET_DIRS=(
    "$HOME/.gemini/config/skills/$SKILL_NAME"
    "$HOME/.claude/skills/$SKILL_NAME"
    "$HOME/.kiro/skills/$SKILL_NAME"
    "$HOME/.config/opencode/skills/$SKILL_NAME"
    "$HOME/.commandcode/skills/$SKILL_NAME"
    "$HOME/.codex/skills/$SKILL_NAME"
    "$HOME/.agents/skills/$SKILL_NAME"
)

for target in "${TARGET_DIRS[@]}"; do
    parent_dir="$(dirname "$target")"
    if [ -d "$parent_dir" ]; then
        if [ "$(readlink -f "$SOURCE_DIR")" = "$(readlink -f "$target" 2>/dev/null || true)" ]; then
            echo "  OK ${target/#$HOME/~} (already source)"
            continue
        fi
        if [ -d "$target" ] && [ ! -L "$target" ]; then
            rm -rf "$target"
        fi
        ln -sfn "$SOURCE_DIR" "$target"
        echo "  OK ${target/#$HOME/~} -> $SKILL_NAME"
    fi
done

echo "Done. You can now run 'sovereign-gate' from any repository on this machine."
