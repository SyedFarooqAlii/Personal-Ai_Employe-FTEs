# Personal AI Employee (FTE) Project

## Project Overview

This repository contains a hackathon project for building a **Personal AI Employee** (Digital FTE - Full-Time Equivalent). The system creates an autonomous AI agent that manages personal and business affairs 24/7 using:

- **Claude Code** as the reasoning/execution engine
- **Obsidian** (Markdown) as the knowledge base and GUI dashboard
- **Python Watcher scripts** for monitoring Gmail, WhatsApp, and file systems
- **MCP (Model Context Protocol) servers** for external actions (email, browser automation, payments)

### Architecture: Perception → Reasoning → Action

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Perception** | Python Watcher Scripts | Monitor Gmail, WhatsApp, filesystems for new items |
| **Reasoning** | Claude Code | Reads tasks, creates plans, makes decisions |
| **Action** | MCP Servers | Send emails, post to social media, process payments |
| **Memory/GUI** | Obsidian Vault | Dashboard.md, task folders, audit logs |

### Key Concepts

- **Watchers**: Lightweight Python scripts that run continuously, detecting new emails, messages, or files and creating `.md` action files in `/Needs_Action`
- **Ralph Wiggum Loop**: A persistence pattern using a Stop hook that keeps Claude iterating until tasks are complete
- **Human-in-the-Loop**: Sensitive actions (payments, sending messages) require approval via file movement (`/Pending_Approval` → `/Approved`)
- **Monday Morning CEO Briefing**: Autonomous weekly audit generating revenue reports, bottleneck analysis, and proactive suggestions

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers |
| GitHub Desktop | Latest | Version control |

### Setup Commands

```bash
# Verify Claude Code installation
claude --version

# Set up Python environment (using uv recommended)
uv init
uv add playwright watchdog google-api-python-client

# Install Node.js dependencies for MCP servers
npm install -g @anthropic/browser-mcp

# Start a watcher script (example)
python scripts/gmail_watcher.py
```

### Folder Structure

```
Personal-Ai_Employe-FTEs/
├── .qwen/skills/           # Qwen skills (browsing-with-playwright)
├── Vault/                  # Obsidian vault (create this)
│   ├── Inbox/              # New items to process
│   ├── Needs_Action/       # Items requiring attention
│   ├── Pending_Approval/   # Awaiting human approval
│   ├── Approved/           # Approved actions ready to execute
│   ├── Done/               # Completed tasks
│   ├── Dashboard.md        # Real-time summary
│   ├── Company_Handbook.md # Rules of engagement
│   └── Business_Goals.md   # Q1/Q2 objectives
└── scripts/                # Watcher scripts (create these)
    ├── gmail_watcher.py
    ├── whatsapp_watcher.py
    └── filesystem_watcher.py
```

### Running the AI Employee

```bash
# 1. Start watchers (background)
python scripts/gmail_watcher.py &
python scripts/whatsapp_watcher.py &

# 2. Start Claude Code with Ralph Wiggum loop
claude "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Development Conventions

### Agent Skills

All AI functionality should be implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview). Use Claude Code to convert automation logic into reusable skills.

### File Naming Conventions

- Action files: `TYPE_Description_YYYY-MM-DD.md` (e.g., `EMAIL_ClientMeeting_2026-01-07.md`)
- Approval requests: `APPROVAL_Action_Recipient_Date.md`
- Briefings: `YYYY-MM-DD_Day_Briefing.md`

### Human-in-the-Loop Pattern

For sensitive actions, Claude writes an approval request file instead of acting directly:

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

### Testing Practices

- Test watchers individually before integrating
- Use mock credentials for development
- Log all actions to `/Audit_Logs/`
- Implement graceful degradation (agent continues if one watcher fails)

## Available Skills

| Skill | Location | Purpose |
|-------|----------|---------|
| `browsing-with-playwright` | `.qwen/skills/browsing-with-playwright/` | Browser automation for WhatsApp Web, payment portals |

## Tiered Achievement Goals

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian vault, 1 watcher, basic Claude integration |
| **Silver** | 20-30 hrs | 2+ watchers, MCP server, HITL workflow, scheduling |
| **Gold** | 40+ hrs | Full integration, Odoo accounting, social media, weekly briefings |
| **Platinum** | 60+ hrs | Cloud deployment, domain specialization, A2A upgrades |

## Resources

- [Ralph Wiggum Stop Hook](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- [Agent Skills Documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [MCP Servers](https://github.com/AlanOgic/mcp-odoo-adv)
- Wednesday Research Meeting: Zoom ID `871 8870 7642`, Passcode `744832`
