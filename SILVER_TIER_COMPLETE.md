# 🥈 Silver Tier - COMPLETE Implementation Guide

## ✅ Silver Tier Requirements (From Hackathon Document)

| # | Requirement | Status | Implementation |
|---|-------------|--------|----------------|
| 1 | All Bronze requirements | ✅ Complete | Filesystem Watcher, Qwen Code integration |
| 2 | Two or more Watcher scripts | ✅ Complete | Gmail + LinkedIn + Filesystem |
| 3 | LinkedIn auto-posting | ✅ Complete | Keyboard-based auto poster |
| 4 | Plan.md generation | ✅ Complete | Plan Generator skill |
| 5 | **One working MCP server** | ✅ **COMPLETE** | Email MCP Server |
| 6 | **HITL approval workflow** | ✅ **COMPLETE** | Approval request system |
| 7 | Scheduling via cron/Task Scheduler | ✅ Complete | Scheduler skill |
| 8 | All as Agent Skills | ✅ Complete | All skills in .qwen/skills/ |

---

## 📁 Complete File Structure

```
Personal-Ai_Employe-FTEs/
├── credentials.json              # Gmail OAuth credentials
├── token.json                    # Gmail auth token
├── scripts/
│   ├── gmail_watcher.py          # ✅ Gmail Watcher
│   ├── linkedin_watcher.py       # ✅ LinkedIn Watcher
│   ├── filesystem_watcher.py     # ✅ Filesystem Watcher
│   ├── orchestrator.py           # ✅ Orchestrator with HITL + MCP
│   ├── hitl_approval.py          # ✅ HITL Approval Helper
│   ├── keyboard_post.py          # ✅ LinkedIn Auto Poster
│   └── requirements.txt          # Python dependencies
├── mcp-servers/
│   └── email_mcp_server.py       # ✅ Email MCP Server
├── Vault/
│   ├── Dashboard.md
│   ├── Needs_Action/             # Pending tasks
│   ├── Pending_Approval/         # ⭐ Awaiting human approval
│   ├── Approved/                 # ⭐ Approved, ready to execute
│   ├── Rejected/                 # ⭐ Rejected actions
│   ├── Done/                     # Completed tasks
│   └── Logs/                     # Audit logs
└── .qwen/skills/                 # All Agent Skills
```

---

## 🚀 How to Run Complete Silver Tier

### Step 1: Start All Watchers

**Open 4 terminal windows:**

```bash
# Terminal 1: Gmail Watcher (checks every 2 minutes)
python scripts/gmail_watcher.py

# Terminal 2: Filesystem Watcher
python scripts/filesystem_watcher.py Vault

# Terminal 3: LinkedIn Watcher (checks every 5 minutes)
python scripts/linkedin_watcher.py Vault --interval 300

# Terminal 4: Orchestrator (processes every 60 seconds)
python scripts/orchestrator.py Vault --continuous --interval 60
```

### Step 2: Test HITL Approval Workflow

**Create a test approval request:**

```bash
python scripts/hitl_approval.py Vault send_email --to "client@example.com" --subject "Test" --body "Hello" --reason "Testing"
```

**This creates:** `Vault/Pending_Approval/APPROVAL_send_email_...md`

**To approve:**
1. Open Obsidian
2. Go to `Pending_Approval/` folder
3. Move the file to `Approved/` folder
4. Orchestrator will detect and execute via MCP server

---

## 🔄 Complete Workflow Examples

### Example 1: Email Approval Workflow

```
1. Gmail Watcher detects important email
   ↓
2. Creates action file in Needs_Action/
   ↓
3. Orchestrator triggers Qwen Code
   ↓
4. Qwen Code determines reply needed
   ↓
5. Qwen Code calls hitl_approval.py to create approval request
   ↓
6. Approval file created in Pending_Approval/
   ↓
7. HUMAN: Move file from Pending_Approval/ → Approved/
   ↓
8. Orchestrator detects approved file
   ↓
9. Orchestrator calls Email MCP Server
   ↓
10. MCP Server sends email via Gmail API
    ↓
11. File moved to Done/
```

### Example 2: Payment Approval Workflow

```
1. Qwen Code detects payment request > $50
   ↓
2. Creates approval request in Pending_Approval/
   ↓
3. HUMAN: Review and move to Approved/ or Rejected/
   ↓
4. If Approved: Orchestrator logs payment (or executes via MCP)
   ↓
5. File moved to Done/
```

---

## 📋 MCP Server Details (Silver Tier Requirement #5)

### Email MCP Server

**Location:** `mcp-servers/email_mcp_server.py`

**Capabilities:**
- Send emails via Gmail API
- Create email drafts
- Search Gmail

**Usage:**

```bash
# Send email
python mcp-servers/email_mcp_server.py send --to "client@example.com" --subject "Invoice" --body "Please find attached..."

# The orchestrator calls this automatically when an approval is approved
```

**Integration:**
- Orchestrator watches `Approved/` folder
- When approval file appears, orchestrator parses action type
- For `send_email` actions, calls MCP server
- MCP server sends email via Gmail API
- File moved to `Done/` after successful send

---

## 📋 HITL Approval Workflow (Silver Tier Requirement #6)

### How It Works

**For Sensitive Actions:**
- Payments over $50
- Emails to new contacts
- Social media posts
- Any irreversible action

**Process:**

1. **Qwen Code detects sensitive action**
2. **Calls `hitl_approval.py`** to create approval request
3. **Approval file created** in `Pending_Approval/` with this format:

```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Invoice #1234
created: 2026-03-18T14:38:25
expires: 2026-03-19T14:38:25
status: pending
---

# Approval Request: Send Email

## Action Details
| Field | Value |
|-------|-------|
| **To** | client@example.com |
| **Subject** | Invoice #1234 |

## Reason
New client - requires approval

## Instructions
### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.
```

4. **Human reviews** the request in Obsidian
5. **Human moves file** to `Approved/` or `Rejected/`
6. **Orchestrator detects** the move
7. **Orchestrator executes** via MCP server
8. **File moved to** `Done/`

### Approval Thresholds (from Company_Handbook.md)

| Action Category | Auto-Approve | Require Approval |
|-----------------|--------------|------------------|
| Email replies | Known contacts | New contacts |
| Payments | < $50 recurring | All new payees, > $50 |
| Social media | Scheduled posts | Replies, DMs |
| File operations | Create, read | Delete, move |

---

## 🧪 Testing Silver Tier

### Test 1: Gmail Watcher

```bash
# Send yourself an email with subject "TEST"
# Wait 2 minutes
# Check: dir Vault\Needs_Action\EMAIL*
```

### Test 2: HITL Approval

```bash
# Create approval request
python scripts/hitl_approval.py Vault send_email --to "test@example.com" --subject "Test" --body "Hello" --reason "Testing"

# Check: dir Vault\Pending_Approval\
# Should see: APPROVAL_send_email_...md

# Move to Approved folder manually
# Orchestrator will execute automatically
```

### Test 3: MCP Server

```bash
# Test MCP server directly
python mcp-servers/email_mcp_server.py send --to "your-email@gmail.com" --subject "MCP Test" --body "This is a test from MCP server"
```

### Test 4: LinkedIn Auto-Post

```bash
python scripts/keyboard_post.py "Test post from Silver Tier AI Employee! #AI #Automation"
```

---

## 📊 Silver Tier Demo Checklist

Use this for your hackathon submission:

- [ ] **Gmail Watcher Running**
  - Show logs detecting new email
  - Show action file created in Needs_Action/
  
- [ ] **LinkedIn Watcher Running**
  - Show notification detection
  - Show lead keyword matching
  
- [ ] **Filesystem Watcher Running**
  - Show file drop detection
  - Show action file creation

- [ ] **HITL Approval Workflow**
  - Show approval request created in Pending_Approval/
  - Demonstrate moving to Approved/
  - Show orchestrator executes via MCP

- [ ] **Email MCP Server**
  - Show MCP server can send emails
  - Show integration with orchestrator

- [ ] **Orchestrator Processing**
  - Show Qwen Code triggered
  - Show files moved to Done/
  - Show Dashboard updated

- [ ] **Scheduler Installed**
  - Show Task Scheduler entries (Windows)
  - Or crontab entries (Unix)

---

## 🎯 Silver Tier Complete!

All requirements from the hackathon document are now implemented:

1. ✅ **Bronze requirements** - Filesystem Watcher, Qwen Code, Dashboard
2. ✅ **2+ Watchers** - Gmail + LinkedIn + Filesystem
3. ✅ **LinkedIn auto-posting** - Keyboard-based poster
4. ✅ **Plan.md generation** - Plan Generator skill
5. ✅ **One working MCP server** - Email MCP Server ✅
6. ✅ **HITL approval workflow** - Approval request system ✅
7. ✅ **Scheduling** - Scheduler skill
8. ✅ **All as Agent Skills** - All skills in .qwen/skills/

**Your Silver Tier AI Employee is COMPLETE!** 🎉
