---
name: claude-resume
description: Project documentation workflow — archive progress, resume sessions with full context
---

# Claude Resume — Project Workflow Skill

A structured workflow for Claude Code that ensures project continuity across sessions. Documents state, decisions, and next steps so you never lose context.

## Core Principles

### 1. Think Before Coding
- Analyze before implementing
- Surface assumptions and uncertainties
- Present trade-offs clearly
- Record rejected alternatives with reasons

### 2. Simplicity First
- Solve the current problem, not future hypotheticals
- No speculative abstractions
- Three similar lines are better than a premature helper

### 3. Surgical Changes
- Change only what's needed
- Don't refactor unrelated code
- Clean up after yourself

### 4. Goal-Driven Execution
- Define success criteria before starting
- Verify after implementation (run tests, start service, check output)
- Don't call it done until it's verified

## Documents

Maintained in the project root directory:

### 1. PROJECT_PLAN.md — Project Plan

**Update when:**
- Architecture or design changes
- Modules added or removed
- Dependencies change
- Significant technical decisions made

**Structure:**
```markdown
# Project Plan

## Overview
[Goal, background, core value]

## Architecture
[Current architecture, diagrams]

## Modules
- [Module 1]: responsibility
- [Module 2]: responsibility

## Tech Stack
[Frameworks, libraries, versions]

## Key Decisions
- [date] Decision: [what]  
  Reason: [why]  
  Impact: [effect on project]

## Rejected Alternatives
- [date] [alternative]: [why rejected]
```

### 2. PROGRESS.md — Progress Log

**Update when:**
- A feature is completed
- A blocker is encountered
- Direction changes
- At the end of every session

**Structure:**
```markdown
# Progress

## Completed
- [date] [task]: brief description and verification

## In Progress
- [task]: status, % complete, ETA

## Todo
- [task]: priority (high/medium/low), dependencies, estimate

## Blockers
- [date] [problem]  
  Status: [resolved/in progress/pending]  
  Solution: [how it was resolved]
```

### 3. HANDOVER.md — Session Handover

**Update when:**
- **Mandatory: end of every session**
- Major feature completed
- User decision needed

**Structure:**
```markdown
# Handover

## Last Updated
[date and time]

## Current State
[development/testing/complete/paused]

## Recent Work
[what was done, key file changes]

## Next Steps
[what to do next, prioritized]

## Quick Start
```bash
[commands to run the project]
```

## Key Context
[File paths, config locations, known issues, pending decisions]
```

### 4. CODE_MAP.md — Code Map

**Update when:**
- New important files added
- File responsibilities change after refactoring
- Architecture adjusts

**Structure:**
```
# Code Map

## Directory Structure
```
project/
├── src/         # source
│   ├── main.rs  # entry point
│   └── ...
└── tests/       # tests
```

## Core Files
### [file path]
- **Responsibility**: [what it does]
- **Key classes/functions**: [name and purpose]
- **Depends on**: [modules it imports]
- **Used by**: [modules that depend on it]

## Data Flow
[how data moves through the system]

## Extension Points
[which files to modify for common changes]
```

### 5. CHANGELOG.md — Change Log

**Update when:**
- End of every session
- Major feature completed

**Structure:**
```markdown
# Changelog

## [date] — Session #[N]

### Added
- [feature/file]

### Changed
- [file]: [description]

### Removed
- [file/feature]

### Fixed
- [issue]: [how it was fixed]

### Decisions
- [decision]: [reason]
```

## Usage

### Initialize a new project
```
/claude-init
```
Creates all required document templates.

### During development
```
/claude-resume
```
The agent will:
1. Read all project documents
2. Generate a state summary
3. List todos and pending decisions
4. Be ready to continue work

### End-of-session check
```
/claude-check
```
The agent will:
1. Scan project files (glob `**/*.py` `**/*.js` `**/*.rs` `**/*.ts` `**/*.go` etc.), compare with CODE_MAP.md, auto-update
2. Verify all documents are current
3. Check HANDOVER.md reflects latest state
4. Update CHANGELOG.md
5. Generate session summary

## Document Checklist

Every session, verify:

- [ ] **PROGRESS.md** reflects latest progress
- [ ] **HANDOVER.md** timestamp is current
- [ ] **HANDOVER.md** recent work section is accurate
- [ ] **HANDOVER.md** next steps are actionable
- [ ] **CHANGELOG.md** records key changes
- [ ] **PROJECT_PLAN.md** updated if architecture changed
- [ ] **CODE_MAP.md** auto-scanned and updated (glob diff)
- [ ] All pending decisions logged in **HANDOVER.md**

## When to Use

**Good for:**
- Multi-session projects
- Handovers between agents or developers
- Complex projects that need context tracking
- Technical decision logging

**Not for:**
- One-off scripts
- Experimental/throwaway code
- Single-session tasks

## Related

- Install: `curl -s https://raw.githubusercontent.com/lwjlume/claude-resume/main/install.sh | bash`
- GitHub: https://github.com/lwjlume/claude-resume
