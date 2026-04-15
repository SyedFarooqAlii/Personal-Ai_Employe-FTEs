# 🥈 Silver Tier - Setup & Run Guide

Quick start guide for running the complete Silver Tier AI Employee system.

---

## 📁 Project Structure

```
Personal-Ai_Employe-FTEs/
├── credentials.json          # Gmail OAuth credentials (YOU HAVE THIS)
├── scripts/
│   ├── start_all_watchers.py    # Unified watcher starter
│   ├── gmail_watcher.py         # Gmail monitoring
│   ├── linkedin_watcher.py      # LinkedIn monitoring & posting
│   ├── whatsapp_watcher.py      # WhatsApp monitoring
│   ├── filesystem_watcher.py    # File drop monitoring (Bronze)
│   ├── orchestrator.py          # Qwen Code orchestrator
│   └── requirements.txt         # Python dependencies
├── Vault/
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   ├── Business_Goals.md
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Done/
│   └── Logs/
└── .qwen/skills/             # All skill definitions
```

---

## ⚡ Quick Start

### Step 1: Install Dependencies

```bash
cd C:\Users\PMLS\Documents\GitHub\Personal-Ai_Employe-FTEs

# Install all Python dependencies
pip install -r scripts/requirements.txt

# Install Playwright for WhatsApp/LinkedIn
playwright install chromium
```

### Step 2: Verify Credentials

You already have `credentials.json` in the project root. ✅

### Step 3: First-Time Gmail Authentication

```bash
# This will open a browser for OAuth
python scripts/gmail_watcher.py Vault --authenticate
```

**What happens:**
1. Browser opens automatically
2. Sign in with your Google account
3. Grant permissions
4. `token.json` is created for future runs

### Step 4: Start All Watchers

```bash
# Start all watchers (Gmail, LinkedIn, Filesystem)
python scripts/start_all_watchers.py Vault --all
```

**Or start individual watchers:**

```bash
# Gmail only
python scripts/gmail_watcher.py Vault

# LinkedIn only
python scripts/linkedin_watcher.py Vault

# Filesystem only
python scripts/filesystem_watcher.py Vault
```

### Step 5: Start Orchestrator

In a **separate terminal**:

```bash
# Process tasks with Qwen Code
python scripts/orchestrator.py Vault --continuous --interval 60
```

### Step 6: Install Scheduler (Optional)

```bash
# Windows: Install scheduled tasks
python .qwen/skills/scheduler/scripts/scheduler.py Vault install --platform windows

# View scheduled tasks
python .qwen/skills/scheduler/scripts/scheduler.py Vault list
```

---

## 🔧 Watcher Configuration

### Gmail Watcher

**File:** `scripts/gmail_watcher.py`

**Default Settings:**
- Check interval: 120 seconds (2 minutes)
- Query: `is:unread is:important`
- Max results: 10 emails per check

**Customize:**
```bash
# Check every 60 seconds
python scripts/gmail_watcher.py Vault --interval 60

# Custom query (e.g., from boss)
python scripts/gmail_watcher.py Vault --query "from:boss@company.com is:unread"

# More results per check
python scripts/gmail_watcher.py Vault --max-results 25
```

**Output:**
- Action files in: `Vault/Needs_Action/EMAIL_*.md`
- Logs in: `Vault/Logs/YYYY-MM-DD.log`

---

### LinkedIn Watcher

**File:** `scripts/linkedin_watcher.py`

**Default Settings:**
- Check interval: 300 seconds (5 minutes)
- Keywords: pricing, quote, service, interested, demo, cost
- Headless: False (shows browser)

**Customize:**
```bash
# Check every 2 minutes
python scripts/linkedin_watcher.py Vault --interval 120

# Custom keywords
python scripts/linkedin_watcher.py Vault --keywords "hiring,opportunity,partnership"

# Headless mode (no browser window)
python scripts/linkedin_watcher.py Vault --headless
```

**Post Content:**
```bash
# Post to LinkedIn
python scripts/linkedin_watcher.py Vault --action post --content "Your post text here"
```

**Output:**
- Action files in: `Vault/Needs_Action/LINKEDIN_*.md`
- Logs in: `Vault/Logs/YYYY-MM-DD.log`

---

### Filesystem Watcher

**File:** `scripts/filesystem_watcher.py`

**Drop Folder:** `Vault/Inbox/Drop/`

**Usage:**
```bash
# Start watcher
python scripts/filesystem_watcher.py Vault

# Custom drop folder
python scripts/filesystem_watcher.py Vault --drop-folder "C:/Users/You/Downloads"
```

**Output:**
- Action files in: `Vault/Needs_Action/FILE_*.md`
- Files moved to: `Vault/Inbox/`

---

## 🔄 Complete Workflow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. DROP FILE or EMAIL ARRIVES or LINKEDIN NOTIFICATION      │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. WATCHER DETECTS & CREATES ACTION FILE                    │
│    Vault/Needs_Action/TYPE_timestamp_description.md         │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. ORCHESTRATOR TRIGGERS QWEN CODE (every 60s)              │
│    - Reads action file                                     │
│    - Reads Company_Handbook.md for rules                   │
│    - Decides action needed                                 │
└─────────────────────┬───────────────────────────────────────┘
                      │
         ┌────────────┴────────────┐
         │                         │
         ▼                         ▼
┌─────────────────┐     ┌─────────────────────┐
│ Simple Task     │     │ Sensitive Action    │
│ - Move to Done  │     │ - Create approval   │
└─────────────────┘     │   request file      │
                        └──────────┬──────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │ Human reviews &     │
                        │ moves to Approved/  │
                        └──────────┬──────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │ Execute & move to   │
                        │ Done/               │
                        └─────────────────────┘
```

---

## 📊 Monitoring & Logs

### Check Dashboard

Open `Vault/Dashboard.md` in Obsidian to see:
- Pending tasks count
- Awaiting approvals
- Recent activity
- Today's priorities

### Check Logs

```bash
# Gmail logs
type Vault\Logs\*-gmail*.log

# LinkedIn logs
type Vault\Logs\*-linkedin*.log

# Orchestrator logs
type Vault\Logs\*-orchestrator.log
```

### Verify Watchers Running

```bash
# Check processes (Windows)
tasklist | findstr python

# Check logs for recent activity
powershell -Command "Get-ChildItem Vault\Logs | Sort-Object LastWriteTime -Descending | Select-Object -First 5"
```

---

## 🐛 Troubleshooting

### Gmail Watcher Issues

**Problem:** Authentication fails
```bash
# Delete token and re-authenticate
del token.json
python scripts/gmail_watcher.py Vault --authenticate
```

**Problem:** No emails detected
- Check Gmail query: `--query "is:unread"`
- Verify labels exist in Gmail
- Check logs for errors

### LinkedIn Watcher Issues

**Problem:** Login loop
- Clear session: `rmdir /s /q %USERPROFILE%\AppData\Roaming\linkedin_session`
- Run non-headless first time
- Complete any CAPTCHA manually

**Problem:** Post fails
- Check content length (< 3000 chars)
- Verify logged in to correct account

### Orchestrator Issues

**Problem:** Qwen Code not found
```bash
# Verify installation
qwen --version

# Reinstall if needed
npm install -g @anthropic/qwen-code
```

**Problem:** Tasks not processing
- Check orchestrator is running
- Verify interval setting (try 30s for testing)
- Check logs for errors

---

## 📈 Testing Silver Tier

### Test Gmail Watcher

1. Send yourself an email with subject "URGENT: Test"
2. Wait 2 minutes (or check logs)
3. Verify action file created in `Needs_Action/`

### Test LinkedIn Watcher

1. Have someone send you a LinkedIn message with "pricing"
2. Wait 5 minutes
3. Verify action file with keywords matched

### Test Filesystem Watcher

1. Drop a file in `Vault/Inbox/Drop/test.txt`
2. Wait 30 seconds
3. Verify action file in `Needs_Action/`

### Test Orchestrator

1. Ensure action files exist in `Needs_Action/`
2. Run orchestrator: `python scripts/orchestrator.py Vault`
3. Check files moved to `Done/`
4. Verify Dashboard.md updated

---

## 🎯 Silver Tier Demo Checklist

Use this for your hackathon submission:

- [ ] **Gmail Watcher Running**
  - Show authentication working
  - Show email detected and action file created
  - Show logs

- [ ] **LinkedIn Watcher Running**
  - Show notification detection
  - Show lead keyword matching
  - Show action file with keywords

- [ ] **Filesystem Watcher Running**
  - Show file drop detection
  - Show action file creation

- [ ] **Orchestrator Processing**
  - Show Qwen Code triggered
  - Show files moved to Done/
  - Show Dashboard updated

- [ ] **HITL Approval**
  - Show approval request created
  - Demonstrate approve/reject workflow

- [ ] **Plan Generation**
  - Show complex task creating Plan.md
  - Show plan with steps

- [ ] **Scheduler Installed**
  - Show Task Scheduler entries (Windows)
  - Or crontab entries (Unix)

---

## 📞 Support

**Documentation:**
- `SILVER_TIER.md` - Complete implementation guide
- `.qwen/skills/*/SKILL.md` - Individual skill docs
- `Personal AI Employee Hackathon 0_*.md` - Hackathon blueprint

**Logs:**
- `Vault/Logs/` - All watcher and orchestrator logs

---

*Silver Tier Setup Guide v1.0*
*Last Updated: 2026-03-11*
