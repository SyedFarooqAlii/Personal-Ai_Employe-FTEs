# 🥈 Silver Tier - Complete Setup Guide (New Account)

## ✅ Pre-Setup Checklist

- [x] New credentials.json in place
- [ ] Gmail API authenticated
- [ ] LinkedIn session saved
- [ ] All watchers tested
- [ ] Orchestrator working

---

## Step 1: Install All Dependencies

```bash
cd C:\Users\PMLS\Documents\GitHub\Personal-Ai_Employe-FTEs

# Install all Python dependencies
pip install -r scripts/requirements.txt

# Install Playwright browsers
playwright install chromium
```

---

## Step 2: Gmail Authentication (REQUIRED)

```bash
# This will open a browser - sign in with your NEW account
python scripts/gmail_watcher.py Vault --authenticate
```

**What happens:**
1. Browser opens automatically
2. Sign in with your Google account
3. Grant Gmail permissions
4. token.json is created

**Verify:**
```bash
# Should show your email
python scripts/gmail_watcher.py Vault
# Wait 30 seconds, then check:
dir Vault\Needs_Action\EMAIL*
```

---

## Step 3: LinkedIn Authentication (REQUIRED)

```bash
# This will open LinkedIn - log in with your account
python scripts/linkedin_watcher.py Vault
```

**What happens:**
1. Browser opens to LinkedIn
2. Log in with your account
3. Session is saved
4. Watcher starts monitoring

**Verify:**
```bash
# Wait 2 minutes, then check:
dir Vault\Needs_Action\LINKEDIN*
```

---

## Step 4: Test Complete Workflow

### 4a. Test Gmail Watcher

```bash
# Send yourself an email with subject "TEST"
# Wait 2 minutes
# Check for action file
dir Vault\Needs_Action\EMAIL*
```

### 4b. Test Filesystem Watcher

```bash
# Create a test file
echo "Test content" > Vault\Inbox\Drop\test.txt
# Wait 30 seconds
# Check for action file
dir Vault\Needs_Action\FILE*
```

### 4c. Test Orchestrator

```bash
# Process all pending items
python scripts/orchestrator.py Vault

# Check Dashboard
type Vault\Dashboard.md
```

---

## Step 5: Start All Watchers

```bash
# Start all watchers at once
python scripts/start_all_watchers.py Vault --all
```

**Or start individually:**

```bash
# Terminal 1: Gmail
python scripts/gmail_watcher.py Vault --interval 120

# Terminal 2: Filesystem
python scripts/filesystem_watcher.py Vault

# Terminal 3: Orchestrator
python scripts/orchestrator.py Vault --continuous --interval 60
```

---

## Step 6: Install Scheduler (Optional)

```bash
# Windows Task Scheduler
python .qwen/skills/scheduler/scripts/scheduler.py Vault install --platform windows

# Verify
python .qwen/skills/scheduler/scripts/scheduler.py Vault list
```

---

## 📊 Silver Tier Verification Checklist

| Component | Command to Test | Expected Result |
|-----------|----------------|-----------------|
| **Gmail Watcher** | `python scripts/gmail_watcher.py Vault` | Detects emails, creates action files |
| **LinkedIn Watcher** | `python scripts/linkedin_watcher.py Vault` | Detects notifications |
| **Filesystem Watcher** | Drop file in `Vault/Inbox/Drop/` | Creates action file |
| **Orchestrator** | `python scripts/orchestrator.py Vault` | Processes files, moves to Done |
| **Qwen Code** | Check logs | Successfully processes tasks |
| **Dashboard** | `type Vault\Dashboard.md` | Shows completed tasks |

---

## 🎯 Quick Start Commands

### Full System Start

```bash
# Terminal 1
python scripts/start_all_watchers.py Vault --all

# Terminal 2 (separate window)
python scripts/orchestrator.py Vault --continuous --interval 60
```

### Individual Components

```bash
# Gmail only
python scripts/gmail_watcher.py Vault --interval 120

# LinkedIn only  
python scripts/linkedin_watcher.py Vault --interval 300

# Filesystem only
python scripts/filesystem_watcher.py Vault

# Orchestrator
python scripts/orchestrator.py Vault --continuous --interval 60
```

---

## 🐛 Troubleshooting

### Gmail Issues

**Problem:** Authentication failed
```bash
# Re-authenticate
python scripts/gmail_watcher.py Vault --authenticate
```

**Problem:** No emails detected
- Check Gmail query: `--query "is:unread"`
- Verify labels exist

### LinkedIn Issues

**Problem:** Session expired
```bash
# Re-login
python scripts/linkedin_watcher.py Vault
```

### Orchestrator Issues

**Problem:** Qwen Code not found
```bash
# Verify installation
qwen --version
```

---

## 📁 Project Structure

```
Personal-Ai_Employe-FTEs/
├── credentials.json          # Your Gmail OAuth (NEW)
├── token.json                # Gmail auth token (created after auth)
├── scripts/
│   ├── gmail_watcher.py      # Gmail monitoring
│   ├── linkedin_watcher.py   # LinkedIn monitoring
│   ├── filesystem_watcher.py # File drop monitoring
│   ├── orchestrator.py       # Qwen Code orchestrator
│   └── start_all_watchers.py # Unified starter
├── Vault/
│   ├── Dashboard.md          # Real-time status
│   ├── Company_Handbook.md   # Rules
│   ├── Business_Goals.md     # Goals
│   ├── Inbox/
│   ├── Needs_Action/         # Pending tasks
│   ├── Done/                 # Completed tasks
│   └── Logs/                 # Logs
└── .qwen/skills/             # All skill definitions
```

---

## ✅ Silver Tier Complete When:

- [ ] Gmail Watcher detects emails
- [ ] Filesystem Watcher detects files
- [ ] Orchestrator processes tasks with Qwen Code
- [ ] Files move from Needs_Action → Done
- [ ] Dashboard shows completed tasks
- [ ] Logs show successful operations

---

*Silver Tier Setup Guide v2.0*
*For New Account Setup*
