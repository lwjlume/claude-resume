#!/usr/bin/env bash
set -euo pipefail

REPO="lwjlume/claude-resume"
BRANCH="main"
CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"
SKILLS_DIR="$CLAUDE_DIR/skills"

echo "==> Installing claude-resume..."

# 1. Ensure skills directory exists
mkdir -p "$SKILLS_DIR"

# 2. Download the skill file
SKILL_URL="https://raw.githubusercontent.com/$REPO/$BRANCH/skills/project-workflow.md"
echo "==> Downloading skill from $SKILL_URL"
if command -v curl &>/dev/null; then
    curl -sSL "$SKILL_URL" -o "$SKILLS_DIR/project-workflow.md"
elif command -v wget &>/dev/null; then
    wget -q "$SKILL_URL" -O "$SKILLS_DIR/project-workflow.md"
else
    echo "Error: need curl or wget" >&2
    exit 1
fi
echo "==> Skill installed to $SKILLS_DIR/project-workflow.md"

# 3. Prompt to add keywords to CLAUDE.md (optional)
CLAUDE_FILE="$CLAUDE_DIR/CLAUDE.md"
if [ -f "$CLAUDE_FILE" ]; then
    if ! grep -q "claude-resume" "$CLAUDE_FILE" 2>/dev/null; then
        echo ""
        echo "==> Optional: add keyword shortcuts to your CLAUDE.md?"
        echo "    This lets you trigger resume/check with simple words."
        echo "    File: $CLAUDE_FILE"
        echo ""
        echo "    Append the following to enable shortcuts:"
        echo ""
        echo "  ## Shortcut keywords"
        echo ""
        echo "  | Keywords | Action |"
        echo "  |----------|--------|"
        echo "  | archive / save progress / 存档 | Run /claude-check, update PROGRESS.md / HANDOVER.md / CHANGELOG.md |"
        echo "  | resume / restore context / 回档 | Run /claude-resume — read all project docs, generate summary |"
        echo ""
        read -rp "    Append to CLAUDE.md? [y/N] " yn
        if [[ "$yn" =~ ^[Yy] ]]; then
            {
                echo ""
                echo "## Shortcut keywords"
                echo ""
                echo "| Keywords | Action |"
                echo "|----------|--------|"
                echo "| archive / save progress / 存档 | Run /claude-check, update PROGRESS.md / HANDOVER.md / CHANGELOG.md |"
                echo "| resume / restore context / 回档 | Run /claude-resume — read all project docs, generate summary |"
            } >> "$CLAUDE_FILE"
            echo "==> Appended to $CLAUDE_FILE"
        fi
    fi
else
    echo ""
    echo "==> No CLAUDE.md found at $CLAUDE_FILE"
    echo "    Create one with keyword shortcuts for resume/archive commands."
fi

echo ""
echo "==> Done! claude-resume installed."
echo ""
echo "Commands available in Claude Code:"
echo "  /claude-init      — Initialize project docs"
echo "  /claude-resume    — Restore context in a new session"
echo "  /claude-check     — End-of-session checklist"
echo ""
echo "Docs: https://github.com/$REPO"
