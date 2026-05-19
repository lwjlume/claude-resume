# Claude Resume

**Seamlessly resume your Claude Code sessions with full context.**

Never lose track of where you left off. `claude-resume` is a lightweight skill for Claude Code that enforces project documentation discipline and lets you restore full session context in seconds.

## Features

- **`/claude-resume`** — Restore full project context in any new session. Reads your project docs and generates a state summary so you can pick up exactly where you stopped.
- **`/claude-check`** — End-of-session checklist. Auto-scans your file tree, updates the code map, syncs progress, and writes the handover doc.
- **`/claude-init`** — Bootstrap a new project with all required docs in one command.

## Key Commands

| Command | What it does | aka |
|---------|-------------|-----|
| `/claude-check` | **Archive end-of-session.** Auto-scan file tree, update CODE_MAP, sync CHANGELOG and HANDOVER | "存档" |
| `/claude-resume` | **Restore project context.** Read all docs and summarize state — pick up where you left off | "回档" |
| `/claude-init` | Initialize project docs from templates | — |

## How It Works

Claude Resume maintains four lightweight documents in your project root:

```
PROJECT_PLAN.md     — Architecture, tech decisions, rejected alternatives
PROGRESS.md         — What's done, what's next, problems encountered
HANDOVER.md         — Session summary, next steps, quick start
CODE_MAP.md         — File tree with annotations, data flow
CHANGELOG.md        — Per-session change log
```

When you start a new session, `/claude-resume` feeds these docs into Claude's context. No database, no vector store, no external services — just plain markdown.

## Installation

### One-line install

```bash
curl -s https://raw.githubusercontent.com/lwjlume/claude-resume/main/install.sh | bash
```

### Manual install

```bash
# Clone the repo
git clone https://github.com/lwjlume/claude-resume.git ~/.claude/skills/claude-resume

# Or just copy the skill file
mkdir -p ~/.claude/skills
cp claude-resume/skills/project-workflow.md ~/.claude/skills/
```

### Optional: add keyword shortcuts to CLAUDE.md

Add to your `~/.claude/CLAUDE.md` to trigger commands with simple words:

```markdown
## Shortcut keywords

| Keywords | Triggered command |
|----------|------------------|
| archive / save progress / 存档 | Run `/claude-check`, update PROGRESS.md / HANDOVER.md / CHANGELOG.md |
| resume / restore context / 回档 | Run `/claude-resume` — read all project docs and generate state summary |
```

You can customize the keywords to anything you prefer — the table just maps your words to commands.

## Usage

### Starting a new project

```bash
/claude-init
```

This creates `PROJECT_PLAN.md`, `PROGRESS.md`, `CODE_MAP.md`, and `HANDOVER.md` with ready-to-fill templates.

### During development

Just code normally. The skill updates docs automatically as work progresses:
- Architecture change → updates PROJECT_PLAN.md
- New file added → CODE_MAP.md gets updated
- Feature completed → PROGRESS.md gets a new entry

### End of session

```bash
/claude-check
```

This triggers:
1. **File tree scan** — scans `**/*.py` `**/*.js` `**/*.rs` `**/*.ts` etc., compares with CODE_MAP.md, updates automatically
2. **Doc sync** — updates HANDOVER.md timestamp, append session summary, update CHANGELOG.md
3. **State snapshot** — ensures "next steps" are clear and actionable

### New session

```bash
/claude-resume
```

Claude reads all project docs and presents:
- Current state summary
- What was done last session
- Next steps and pending decisions
- Code structure overview

## Why not...

- **...just use CLAUDE.md?** CLAUDE.md is global per-project config, not a per-session progress tracker. It doesn't capture "what changed this session" or "what's blocking me."
- **...a vector database?** Overkill for session continuity. Markdown files are human-readable, diff-able, git-friendly, and work without any external service.
- **...Claude's built-in memory?** Memory is implicit and hard to review. These docs are explicit — you can open and read them anytime.

## Requirements

- Claude Code (CLI)
- No external dependencies

## Project Status

Active development. Tested daily with real projects.

## License

MIT
