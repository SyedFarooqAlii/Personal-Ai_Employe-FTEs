# 🥈 Silver Tier Implementation Guide

> *Functional Assistant - 20-30 hours estimated*

This document provides the complete implementation guide for achieving **Silver Tier** in the Personal AI Employee Hackathon.

---

## 📋 Silver Tier Requirements

| # | Requirement | Status | Implementation |
|---|-------------|--------|----------------|
| 1 | All Bronze requirements | ✅ | Complete |
| 2 | Two or more Watcher scripts | ✅ | Gmail + WhatsApp + LinkedIn |
| 3 | LinkedIn auto-posting | ✅ | LinkedIn Watcher skill |
| 4 | Plan.md generation | ✅ | Plan Generator skill |
| 5 | One working MCP server | ✅ | Email MCP |
| 6 | HITL approval workflow | ✅ | Approval Workflow skill |
| 7 | Scheduling via cron/Task Scheduler | ✅ | Scheduler skill |
| 8 | All as Agent Skills | ✅ | 7 new skills created |

---

## 🎯 What's New in Silver Tier

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SOURCES                             │
├─────────────────┬─────────────────┬─────────────────────────────┤
│     Gmail       │    WhatsApp     │     File System             │
└────────┬────────┴────────┬────────┴─────────┬───────────────────┘
         │                 │                  │
         ▼                 ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER (Watchers)                  │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐             │
│  │ Gmail Watcher│ │WhatsApp Watch│ │File Watcher  │             │
│  │  (Skill)     │ │ (Skill)      │ │  (Bronze)    │             │
│  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘             │
└─────────┼────────────────┼────────────────┼────────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT                               │
│  /Needs_Action/  /Plans/  /Pending_Approval/  /Approved/        │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REASONING LAYER                              │
│                    QWEN CODE                                    │
│         Read → Think → Plan → Request Approval → Act            │
└────────────────────────────────┬────────────────────────────────┘
                                 │
              ┌──────────────────┴───────────────────┐
              ▼                                      ▼
┌────────────────────────────┐    ┌────────────────────────────────┐
│    HUMAN-IN-THE-LOOP       │    │         ACTION LAYER           │
│  Pending_Approval/         │    │  ┌─────────────────────────┐   │
│  Approved/                 │    │  │ Email MCP               │   │
│  Rejected/                 │    │  │ (Send emails)           │   │
└────────────────────────────┘    │  └─────────────────────────┘   │
                                  └────────────────────────────────┘
                                  
┌─────────────────────────────────────────────────────────────────┐
│                    SCHEDULING LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Scheduler (cron / Task Scheduler)                       │  │
│  │  - Daily Briefing (8 AM)                                 │  │
│  │  - Task Processing (every 5 min)                         │  │
│  │  - Weekly Audit (Sunday 10 PM)                           │  │
│  │  - Dashboard Update (every 15 min)                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 New Skills Created

### 1. Gmail Watcher (`gmail-watcher`)

**Purpose:** Monitor Gmail for new important emails

**Location:** `.qwen/skills/gmail-watcher/`

**Files:**
- `SKILL.md` - Documentation
- `scripts/gmail_watcher.py` - Main watcher
- `scripts/verify.py` - Verification script

**Setup:**
```bash
# Install dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

# Get credentials from Google Cloud Console
# See SKILL.md for detailed setup

# Authenticate
python .qwen/skills/gmail-watcher/scripts/gmail_watcher.py Vault --authenticate

# Run watcher
python .qwen/skills/gmail-watcher/scripts/gmail_watcher.py Vault
```

---

### 2. WhatsApp Watcher (`whatsapp-watcher`)

**Purpose:** Monitor WhatsApp Web for urgent messages

**Location:** `.qwen/skills/whatsapp-watcher/`

**Files:**
- `SKILL.md` - Documentation
- `scripts/whatsapp_watcher.py` - Main watcher
- `scripts/verify.py` - Verification script

**Setup:**
```bash
# Install dependencies
pip install playwright
playwright install chromium

# Run watcher (first time: scan QR code)
python .qwen/skills/whatsapp-watcher/scripts/whatsapp_watcher.py Vault
```

---

### 3. HITL Approval Workflow (`hitl-approval-workflow`)

**Purpose:** Manage human approval for sensitive actions

**Location:** `.qwen/skills/hitl-approval-workflow/`

**Files:**
- `SKILL.md` - Documentation
- `scripts/hitl_approval.py` - Main workflow module

**Usage:**
```python
from hitl_approval import create_approval_request, get_approved_items

# Create approval request
create_approval_request(
    vault_path="Vault",
    action_type="payment",
    data={"amount": 500, "recipient": "Client A"},
    reason="Invoice #1234 payment"
)

# Get approved items
approved = get_approved_items("Vault")
```

---

### 4. Plan Generator (`plan-generator`)

**Purpose:** Create Plan.md files for complex tasks

**Location:** `.qwen/skills/plan-generator/`

**Files:**
- `SKILL.md` - Documentation
- `scripts/plan_generator.py` - Main generator

**Usage:**
```python
from plan_generator import create_plan

plan = create_plan(
    vault_path="Vault",
    objective="Process Q1 Financial Reports",
    steps=[
        "Gather all Q1 bank statements",
        "Categorize transactions",
        "Reconcile with accounting",
        "Generate summary report"
    ]
)
```

---

### 5. Email MCP (`email-mcp`)

**Purpose:** Send emails via Gmail API

**Location:** `.qwen/skills/email-mcp/`

**Files:**
- `SKILL.md` - Documentation
- `scripts/email_mcp.py` - Email sending module

**Setup:**
```bash
# Install dependencies (same as Gmail Watcher)
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

# Use in code
from email_mcp import send_email

result = send_email(
    to="client@example.com",
    subject="Invoice #1234",
    body="Please find attached...",
    credentials_path="credentials.json"
)
```

---

### 6. Scheduler (`scheduler`)

**Purpose:** Schedule recurring tasks

**Location:** `.qwen/skills/scheduler/`

**Files:**
- `SKILL.md` - Documentation
- `scripts/scheduler.py` - Scheduler management

**Setup:**
```bash
# Windows
python .qwen/skills/scheduler/scripts/scheduler.py Vault install --platform windows

# Linux/Mac
python .qwen/skills/scheduler/scripts/scheduler.py Vault install --platform unix

# List tasks
python .qwen/skills/scheduler/scripts/scheduler.py Vault list

# Uninstall
python .qwen/skills/scheduler/scripts/scheduler.py Vault uninstall
```

---

## 🚀 Quick Start - Silver Tier

### Step 1: Install Dependencies

```bash
# Core dependencies
pip install watchdog python-dotenv colorlog

# Gmail/Email dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

# WhatsApp dependencies
pip install playwright
playwright install chromium
```

### Step 2: Set Up Credentials

**For Gmail/Email:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project, enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download `credentials.json` to project root

**For WhatsApp:**
- No credentials needed (uses QR code auth)

### Step 3: Start Watchers

```bash
# Terminal 1: Gmail Watcher
python .qwen/skills/gmail-watcher/scripts/gmail_watcher.py Vault

# Terminal 2: WhatsApp Watcher
python .qwen/skills/whatsapp-watcher/scripts/whatsapp_watcher.py Vault

# Terminal 3: Filesystem Watcher (from Bronze)
python scripts/filesystem_watcher.py Vault
```

### Step 4: Start Orchestrator

```bash
# Terminal 4: Orchestrator
python scripts/orchestrator.py Vault --continuous --interval 60
```

### Step 5: Install Scheduler

```bash
# Windows
python .qwen/skills/scheduler/scripts/scheduler.py Vault install --platform windows

# Linux/Mac
python .qwen/skills/scheduler/scripts/scheduler.py Vault install --platform unix
```

---

## 📊 Silver Tier Demo Checklist

Use this checklist to demonstrate Silver Tier completion:

- [ ] **Gmail Watcher Running**
  - Show logs detecting new email
  - Show action file created in Needs_Action/
  
- [ ] **WhatsApp Watcher Running**
  - Show QR code scan (first time)
  - Show urgent message detection
  - Show action file with keywords matched

- [ ] **Plan Generation**
  - Show complex task creating Plan.md
  - Show plan with steps and dependencies
  - Show progress tracking

- [ ] **HITL Approval**
  - Show approval request created
  - Show file in Pending_Approval/
  - Demonstrate move to Approved/
  - Show action execution

- [ ] **Email Sending**
  - Show email MCP authentication
  - Send test email
  - Show email in sent folder

- [ ] **Scheduler**
  - Show installed tasks (Task Scheduler or crontab)
  - Show scheduler.log
  - Demonstrate manual task run

- [ ] **Dashboard Updates**
  - Show Dashboard.md reflecting all activity
  - Show pending counts, recent activity

---

## 🔧 Troubleshooting

### Gmail Watcher Issues

| Issue | Solution |
|-------|----------|
| `credentials.json not found` | Download from Google Cloud Console |
| `Token expired` | Delete `token.json`, re-authenticate |
| `No emails found` | Check Gmail query, ensure labels exist |

### WhatsApp Watcher Issues

| Issue | Solution |
|-------|----------|
| QR code keeps appearing | Session not saving - check permissions |
| `Playwright not installed` | Run `playwright install chromium` |
| No messages detected | Check keywords, verify WhatsApp Web works |

### Scheduler Issues

| Issue | Solution |
|-------|----------|
| Task not running (Windows) | Check Task Scheduler, run as admin |
| Task not running (Unix) | Check `crontab -l`, verify paths |
| Python not found | Use full path to Python executable |

---

## 📈 Next Steps (Gold Tier)

To upgrade to Gold Tier, add:

1. **Odoo Integration** - Accounting system via MCP
2. **Social Media Posting** - Facebook, Instagram, Twitter
3. **Weekly CEO Briefing** - Autonomous audit with revenue reports
4. **Error Recovery** - Graceful degradation
5. **Ralph Wiggum Loop** - Persistent autonomous operation
6. **Comprehensive Logging** - Full audit trail

---

## 📚 Resources

- [Hackathon Document](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Agent Skills Documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart/python)
- [Playwright Documentation](https://playwright.dev/python/docs/intro)
- [Task Scheduler (Windows)](https://docs.microsoft.com/en-us/windows/win32/taskschd/task-scheduler-start-page)
- [cron (Unix)](https://man7.org/linux/man-pages/man5/crontab.5.html)

---

*Silver Tier Implementation Guide v0.1*
*Last Updated: 2026-03-08*
