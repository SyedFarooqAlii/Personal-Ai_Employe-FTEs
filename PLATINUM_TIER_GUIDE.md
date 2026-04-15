# Platinum Tier - Cloud Deployment Guide

## Overview

This guide covers deploying the AI Employee to the cloud for 24/7 operation.

## Architecture

- **Cloud VM**: Runs email watchers, social media watchers, and draft agent
- **Local Machine**: Runs WhatsApp, approvals, payments, and final execution
- **Sync**: Git-based vault sync (secrets never sync)

## Prerequisites

1. Cloud VM (Oracle Cloud Free Tier recommended)
   - 1 OCPU, 1GB RAM minimum
   - Ubuntu 22.04 LTS
   - Public IP address

2. Domain name (optional, for HTTPS)

3. GitHub repository for vault sync

## Step 1: Create Oracle Cloud Free VM

1. Go to: https://www.oracle.com/cloud/free/
2. Sign up for free account
3. Create VM instance:
   - Shape: VM.Standard.E2.1.Micro (Free)
   - OS: Ubuntu 22.04
   - Add SSH key
4. Note public IP address

## Step 2: Install Dependencies on Cloud VM

```bash
# SSH into VM
ssh -i your-key.pem ubuntu@YOUR_VM_IP

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3 python3-pip python3-venv -y

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash -
sudo apt install nodejs -y

# Install Docker (for Odoo)
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker ubuntu

# Install Git
sudo apt install git -y
```

## Step 3: Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/Personal-Ai_Employe-FTEs.git
cd Personal-Ai_Employe-FTEs
```

## Step 4: Set Up Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt
```

## Step 5: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env
```

**IMPORTANT: Cloud .env should ONLY contain:**
- Gmail credentials
- Social media tokens
- NO WhatsApp sessions
- NO payment credentials
- NO banking tokens

## Step 6: Set Up Cloud Watchers

Cloud runs these watchers:
- Gmail Watcher
- Facebook Watcher
- Twitter Watcher
- Cloud Draft Agent

Local runs these:
- WhatsApp Watcher
- Payment MCP
- Final Orchestrator

## Step 7: Start Cloud Services

```bash
# Start Gmail watcher
nohup python3 scripts/gmail_watcher.py > logs/gmail.log 2>&1 &

# Start Facebook watcher
nohup python3 scripts/facebook_watcher.py > logs/facebook.log 2>&1 &

# Start cloud draft agent
nohup python3 scripts/cloud_draft_agent.py > logs/drafts.log 2>&1 &
```

## Step 8: Set Up Systemd Services

Create service files for auto-start on boot:

```bash
# Create service for Gmail watcher
sudo nano /etc/systemd/system/ai-employee-gmail.service
```

Content:
```ini
[Unit]
Description=AI Employee Gmail Watcher
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Personal-Ai_Employe-FTEs
Environment=PATH=/home/ubuntu/Personal-Ai_Employe-FTEs/.venv/bin
ExecStart=/home/ubuntu/Personal-Ai_Employe-FTEs/.venv/bin/python scripts/gmail_watcher.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable services:
```bash
sudo systemctl enable ai-employee-gmail
sudo systemctl start ai-employee-gmail
```

## Step 9: Set Up Vault Sync (Git)

```bash
# Configure Git
git config --global user.email "ai-employee@example.com"
git config --global user.name "AI Employee Cloud"

# Set up auto-sync cron
crontab -e

# Add this line (sync every 5 minutes)
*/5 * * * * cd /home/ubuntu/Personal-Ai_Employe-FTEs && git pull && git add -A && git commit -m "Cloud sync" && git push
```

## Step 10: Security Hardening

```bash
# Set up firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# Set up fail2ban
sudo apt install fail2ban -y
sudo systemctl enable fail2ban

# Disable password SSH (use keys only)
sudo nano /etc/ssh/sshd_config
# Set: PasswordAuthentication no
sudo systemctl restart sshd
```

## Step 11: Monitoring

```bash
# Install monitoring
sudo apt install htop net-tools -y

# Check logs
tail -f logs/gmail.log
tail -f logs/drafts.log

# Check services
sudo systemctl status ai-employee-gmail
```

## Local Machine Setup

On your local machine:

```bash
# Start local watchers
python scripts/whatsapp_watcher.py
python scripts/orchestrator.py Vault --continuous

# Local .env contains SENSITIVE credentials:
# - WhatsApp sessions
# - Payment credentials
# - Banking tokens
# NEVER sync this file to cloud!
```

## Vault Sync Rules

### Files That SYNC (Cloud ↔ Local):
- ✅ Markdown files (.md)
- ✅ Action files
- ✅ Approval requests
- ✅ Completed tasks
- ✅ Dashboard.md
- ✅ Briefings

### Files That NEVER Sync:
- ❌ .env files (secrets)
- ❌ WhatsApp sessions
- ❌ Payment credentials
- ❌ Banking tokens
- ❌ Token files (token.json)

## Testing Platinum Tier

### Test 1: Cloud Drafts, Local Executes

1. Email arrives while Local is offline
2. Cloud watcher detects it
3. Cloud creates draft in `/Drafts/`
4. Local comes online, syncs vault
5. Human approves draft
6. Local executes via MCP
7. File moves to `/Done/`

### Test 2: 24/7 Operation

1. Shut down Local machine
2. Cloud continues monitoring
3. Cloud creates drafts for all incoming items
4. Restart Local machine
5. Sync pulls all cloud drafts
6. Process accumulated items

## Troubleshooting

### Cloud Service Not Starting
```bash
sudo systemctl status ai-employee-gmail
sudo journalctl -u ai-employee-gmail -f
```

### Git Sync Fails
```bash
cd /home/ubuntu/Personal-Ai_Employe-FTEs
git status
git pull --rebase
git push
```

### Vault Conflicts
```bash
# Local always wins for Dashboard.md
git checkout --theirs Vault/Dashboard.md
git add Vault/Dashboard.md
git commit -m "Resolve conflict"
```

## Cost Estimate

| Resource | Cost |
|----------|------|
| Oracle Cloud Free VM | $0 (Always Free) |
| Domain name | $10/year (optional) |
| SSL Certificate | $0 (Let's Encrypt) |
| **Total** | **$0 - $10/year** |

---

*Platinum Tier - Cloud Deployment Guide*
