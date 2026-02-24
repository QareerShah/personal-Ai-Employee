# Personal AI Employee - Project Context

## Project Overview

This is a **hackathon project** for building a "Digital FTE" (Full-Time Equivalent) — an autonomous AI employee that manages personal and business affairs 24/7. The architecture is **local-first, agent-driven, and human-in-the-loop**.

**Core Concept:** Transform Claude Code from a chatbot into a proactive business partner that:
- Monitors communications (Gmail, WhatsApp, LinkedIn)
- Manages tasks and accounting
- Generates executive briefings ("Monday Morning CEO Briefing")
- Takes autonomous actions with human approval for sensitive operations

## Architecture

### The Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **The Brain** | Claude Code | Reasoning engine |
| **The Memory/GUI** | Obsidian (Markdown) | Dashboard & knowledge base |
| **The Senses** | Python Watcher scripts | Monitor Gmail, WhatsApp, filesystems |
| **The Hands** | MCP Servers | External actions (email, browser, payments) |
| **Browser Automation** | Playwright MCP | Web interaction, form filling, scraping |

### Key Patterns

1. **Watcher Architecture:** Lightweight Python scripts run continuously, detecting changes and creating `.md` files in `/Needs_Action` folder
2. **Ralph Wiggum Loop:** A Stop hook pattern that keeps Claude iterating until multi-step tasks are complete
3. **Human-in-the-Loop (HITL):** Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
4. **File-Based Orchestration:** Agents communicate by writing/reading Markdown files in structured folders

### Folder Structure

```
personal-Ai-Employee/
├── .qwen/skills/           # Qwen skills (browser automation)
├── scripts/                # Helper scripts (MCP client, server management)
├── Vault/                  # Obsidian vault (created during setup)
│   ├── Inbox/              # Raw incoming items
│   ├── Needs_Action/       # Items requiring processing
│   ├── In_Progress/        # Currently being handled
│   ├── Done/               # Completed tasks
│   ├── Pending_Approval/   # Awaiting human approval
│   ├── Approved/           # Approved actions ready to execute
│   ├── Plans/              # Multi-step task plans
│   ├── Briefings/          # CEO briefings
│   └── Accounting/         # Financial records
└── skills-lock.json        # Skill versioning
```

## Available Skills

### browsing-with-playwright

Browser automation via Playwright MCP server for web scraping, form submission, and UI testing.

**Server Management:**
```bash
# Start server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Stop server
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify server
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

**Key Tools:** `browser_navigate`, `browser_snapshot`, `browser_click`, `browser_type`, `browser_fill_form`, `browser_take_screenshot`, `browser_run_code`

See `.qwen/skills/browsing-with-playwright/SKILL.md` for full documentation.

## Building & Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers |
| GitHub Desktop | Latest | Version control |

### Setup Checklist

1. Install all prerequisites above
2. Create Obsidian vault named `AI_Employee_Vault`
3. Verify Claude Code: `claude --version`
4. Set up Python virtual environment (UV recommended)
5. Install Playwright: `npm install -D @playwright/mcp`

### Running Watchers (Example)

```bash
# Gmail Watcher
python watchers/gmail_watcher.py --vault /path/to/vault --credentials /path/to/creds.json

# File System Watcher
python watchers/filesystem_watcher.py --vault /path/to/vault --watch-folder /path/to/drop

# WhatsApp Watcher (Playwright-based)
python watchers/whatsapp_watcher.py --vault /path/to/vault --session /path/to/session
```

### Starting Claude Code Loop

```bash
# Ralph Wiggum pattern for autonomous operation
claude "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Development Conventions

### Coding Style

- **Python:** Type hints, ABC base classes for watchers, logging module
- **Markdown:** YAML frontmatter for metadata (`type`, `status`, `created`, etc.)
- **Error Handling:** Graceful degradation with audit logging

### Testing Practices

- Each watcher follows `BaseWatcher` abstract class pattern
- Verify scripts available for MCP server health checks
- Human-in-the-loop approval workflow for sensitive actions

### Contribution Guidelines

This is a hackathon project with tiered deliverables:

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian dashboard, 1 watcher, basic folder structure |
| **Silver** | 20-30 hrs | 2+ watchers, MCP integration, approval workflow |
| **Gold** | 40+ hrs | Full integration, Odoo accounting, Ralph Wiggum loop |
| **Platinum** | 60+ hrs | Cloud deployment, always-on watchers, A2A upgrades |

## Key Files

| File | Description |
|------|-------------|
| `Personal AI Employee Hackathon 0_...md` | Comprehensive blueprint (1201 lines) |
| `skills-lock.json` | Skill versioning and source tracking |
| `.qwen/skills/browsing-with-playwright/SKILL.md` | Browser automation skill docs |
| `.qwen/skills/browsing-with-playwright/scripts/mcp-client.py` | Universal MCP client (HTTP + stdio) |

## Resources

- **Zoom Meetings:** Wednesdays 10:00 PM (First: Jan 7, 2026)
- **YouTube:** https://www.youtube.com/@panaversity
- **Ralph Wiggum Reference:** https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum

## Security Notes

- Secrets never sync via vault (`.env`, tokens, banking credentials stay local)
- WhatsApp sessions stored locally only
- Cloud agents operate in draft-only mode; Local executes final actions
