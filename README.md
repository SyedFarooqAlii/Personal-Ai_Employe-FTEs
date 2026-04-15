# 🤖 Personal AI Employee

> *Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.*

A Personal AI Employee system built with **Qwen Code** and **Obsidian** that autonomously manages tasks, files, and business operations 24/7.

## 🏆 Tier Status

| Tier | Status | Description |
|------|--------|-------------|
| 🥉 **Bronze** | ✅ Complete | Foundation with Filesystem Watcher |
| 🥈 **Silver** | ✅ Complete | Gmail + WhatsApp + LinkedIn Watchers, MCP, HITL, Scheduler |
| 🥇 **Gold** | ✅ **COMPLETE** | Odoo, Facebook/Instagram, Twitter, CEO Briefings, Audit Logging, Ralph Loop |
| 💎 **Platinum** | ⏳ Pending | Cloud deployment, Multi-agent |

---

## 📋 Overview

This is a **Gold Tier** implementation of the Personal AI Employee Hackathon. It provides:

- **Bronze Tier** (Foundation):
  - Monitors a drop folder for new files
  - Creates actionable tasks in Obsidian
  - Processes items using Qwen Code
  - Tracks all actions with audit logs

- **Silver Tier** (Functional Assistant):
  - Gmail Watcher for important emails
  - WhatsApp Watcher for urgent messages
  - LinkedIn Watcher for lead generation & auto-posting
  - Email MCP for sending emails
  - Human-in-the-Loop approval workflow
  - Plan generation for complex tasks
  - Scheduled tasks via cron/Task Scheduler

- **Gold Tier** (Autonomous Employee): ⭐ NEW
  - **Odoo Accounting Integration** - Self-hosted ERP via Docker + MCP server
  - **Facebook/Instagram Integration** - Official Graph API for posting & analytics
  - **Twitter/X Integration** - Post tweets and get engagement summaries
  - **CEO Briefing Generator** - Weekly autonomous business audit with suggestions
  - **Audit Logging** - Comprehensive compliance and debugging logs
  - **Ralph Wiggum Loop** - Autonomous multi-step task completion
  - **Error Recovery** - Graceful degradation and retry logic
  - **Simple Accounting** - SQLite-based alternative to Odoo (no Docker required)

### Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Drop Folder   │────▶│  Filesystem      │────▶│  Needs_Action   │
│   (Input)       │     │  Watcher         │     │  Folder         │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                                                          ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Dashboard.md  │◀────│   Orchestrator   │◀────│  Claude Code    │
│   (Status)      │     │   (Coordinator)  │     │  (Reasoning)    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| [Qwen Code](https://github.com/anthropics/qwen-code) | Active subscription | Primary reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base & dashboard |
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts |
| [Node.js](https://nodejs.org/) | v24+ LTS | Qwen Code |

### Installation

#### 1. Clone or Download

```bash
cd C:\Users\PMLS\Documents\GitHub\Personal-Ai_Employe-FTEs
```

#### 2. Set Up Python Environment

```bash
# Using uv (recommended)
uv venv
uv pip install -r scripts/requirements.txt

# Or using pip
python -m venv .venv
.venv\Scripts\activate
pip install -r scripts/requirements.txt
```

#### 3. Verify Qwen Code

```bash
qwen --version
```

If not installed:
```bash
npm install -g @anthropic/qwen-code
```

#### 4. Open Vault in Obsidian

1. Open Obsidian
2. Click "Open folder as vault"
3. Select the `Vault` folder in this repository

---

## 📁 Folder Structure

```
Personal-Ai_Employe-FTEs/
├── Vault/                      # Obsidian vault
│   ├── Inbox/                  # Files dropped for processing
│   │   └── Drop/               # Drop folder for Filesystem Watcher
│   ├── Needs_Action/           # Items requiring attention
│   ├── Plans/                  # Action plans created by AI
│   ├── Pending_Approval/       # Awaiting human decision
│   ├── Approved/               # Ready to execute
│   ├── Rejected/               # Declined actions
│   ├── Done/                   # Completed items
│   ├── Logs/                   # Audit logs
│   ├── Accounting/             # Financial records
│   ├── Briefings/              # CEO briefings
│   ├── Invoices/               # Generated invoices
│   ├── Dashboard.md            # Real-time summary
│   ├── Company_Handbook.md     # Rules of engagement
│   └── Business_Goals.md       # Objectives & metrics
├── scripts/
│   ├── base_watcher.py         # Abstract base class for watchers
│   ├── filesystem_watcher.py   # File system monitoring
│   ├── orchestrator.py         # Main orchestration script
│   └── requirements.txt        # Python dependencies
├── QWEN.md                     # Project documentation
└── README.md                   # This file
```

---

## 🎯 Usage

### Method 1: File Drop (Recommended)

1. **Start the Filesystem Watcher:**

```bash
cd C:\Users\PMLS\Documents\GitHub\Personal-Ai_Employe-FTEs
python scripts/filesystem_watcher.py Vault
```

2. **Drop a file** into `Vault/Inbox/Drop/`

3. The watcher will:
   - Move the file to `Vault/Inbox/`
   - Create an action file in `Vault/Needs_Action/`
   - Generate a preview (for text files)

### Method 2: Manual Task Creation

1. Create a `.md` file directly in `Vault/Needs_Action/`:

```markdown
---
type: manual_task
priority: normal
created: 2026-02-28T14:00:00Z
---

# Task: Review Q1 Budget

## Description
Review the Q1 budget spreadsheet and categorize expenses.

## Files
- `Inbox/Q1_Budget.xlsx`

## Suggested Actions
- [ ] Categorize each expense
- [ ] Flag unusual items
- [ ] Create summary report
```

### Method 3: Run Orchestrator

**One-shot mode:**
```bash
python scripts/orchestrator.py Vault
```

**Continuous mode:**
```bash
python scripts/orchestrator.py Vault --continuous --interval 60
```

### Method 4: Direct Qwen Code

```bash
cd Vault
qwen "Process all items in Needs_Action folder and update Dashboard"
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# .env - NEVER commit this file
DRY_RUN=true
VAULT_PATH=C:/Users/PMLS/Documents/GitHub/Personal-Ai_Employe-FTEs/Vault
LOG_LEVEL=INFO
```

### Watcher Configuration

Edit `scripts/filesystem_watcher.py` to customize:

```python
# Check interval (seconds)
check_interval=30

# Drop folder location
drop_folder = vault_path / 'Inbox' / 'Drop'
```

### Orchestrator Configuration

Edit `scripts/orchestrator.py` to customize:

```python
# Continuous mode interval
interval=60

# Claude Code timeout (seconds)
timeout=300
```

---

## 📊 Bronze Tier Deliverables

This implementation includes all Bronze Tier requirements:

- [x] **Obsidian vault** with Dashboard.md and Company_Handbook.md
- [x] **One working Watcher script** (Filesystem Watcher)
- [x] **Claude Code integration** for reading/writing to vault
- [x] **Basic folder structure**: /Inbox, /Needs_Action, /Done
- [x] **Agent Skills ready** - all logic can be converted to skills

---

## 🎓 Next Steps (Silver Tier)

To upgrade to Silver Tier, add:

1. **Gmail Watcher** - Monitor Gmail for important emails
2. **WhatsApp Watcher** - Monitor WhatsApp for urgent messages
3. **MCP Server** - Send emails autonomously
4. **Approval Workflow** - Human-in-the-loop for sensitive actions
5. **Scheduled Tasks** - cron/Task Scheduler integration

---

## 🐛 Troubleshooting

### Claude Code not found

```bash
# Install globally
npm install -g @anthropic/claude-code

# Verify installation
claude --version
```

### Watcher not detecting files

1. Ensure the drop folder exists: `Vault/Inbox/Drop/`
2. Check file permissions
3. Verify the watcher is running (check logs)

### Orchestrator fails silently

1. Check logs in `Vault/Logs/`
2. Ensure Qwen Code has access to the vault
3. Run with `--verbose` flag if available

---

## 📝 Example Workflow

### Processing a Dropped File

1. **Drop a file:**
   - Save `invoice.pdf` to `Vault/Inbox/Drop/`

2. **Watcher detects it:**
   - Creates `Vault/Inbox/FILE_abc123_invoice.pdf`
   - Creates `Vault/Needs_Action/FILE_2026-02-28_invoice.pdf.md`

3. **Orchestrator triggers Qwen:**
   - Reads the action file
   - Determines action needed
   - Creates plan or requests approval

4. **Human reviews (if needed):**
   - Check `Vault/Pending_Approval/`
   - Move to `Approved/` or `Rejected/`

5. **Task completes:**
   - File moved to `Vault/Done/`
   - Dashboard updated

---

## 🔒 Security Notes

- **Never commit** `.env` files with credentials
- **Review approvals** before executing sensitive actions
- **Check logs** regularly in `Vault/Logs/`
- **Use dry-run mode** during development

---

## 📚 Resources

- [Hackathon Document](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Qwen Code Documentation](https://docs.anthropic.com/qwen-code/)
- [Obsidian Help](https://help.obsidian.md/)
- [Agent Skills](https://platform.qwen.com/docs/en/agents-and-tools/agent-skills/overview)
- [Ralph Wiggum Pattern](https://github.com/anthropics/qwen-code/tree/main/.qwen/plugins/ralph-wiggum)

---

## 🤝 Contributing

This is a hackathon project. Feel free to:
- Fork and enhance
- Add new Watcher types
- Improve orchestration logic
- Share your implementations

---

## 📄 License

This project is part of the Personal AI Employee Hackathon 0.
All participants retain rights to their implementations.

---

*Built with ❤️ for the Personal AI Employee Hackathon 0*
*Version: 0.1 (Bronze Tier)*
*Last Updated: 2026-02-28*
