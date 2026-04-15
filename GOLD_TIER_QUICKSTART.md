# 🚀 GOLD TIER - QUICK START GUIDE

## ⚡ Fast Setup (5 Minutes)

### Step 1: Start Odoo (Accounting System)

**Run this in Terminal 1:**
```bash
cd C:\Users\PMLS\Documents\GitHub\Personal-Ai_Employe-FTEs\odoo
docker-compose up -d
```

Wait 30 seconds, then open: **http://localhost:8069**

**First Time Setup:**
1. Create database: `odoo_db`
2. Set admin password (remember this!)
3. Install **Accounting** app

---

### Step 2: Create .env File

Create `.env` in project root:

```bash
# Odoo Credentials
ODOO_URL=http://localhost:8069
ODOO_DB=odoo_db
ODOO_USERNAME=admin
ODOO_PASSWORD=your-admin-password

# Facebook/Instagram (Optional - for social media posting)
FACEBOOK_PAGE_ACCESS_TOKEN=your-token
FACEBOOK_PAGE_ID=your-page-id
INSTAGRAM_BUSINESS_ACCOUNT_ID=your-account-id

# Twitter (Optional)
TWITTER_USERNAME=your-username
TWITTER_PASSWORD=your-password
```

---

### Step 3: Start Watchers (4 Terminals)

**Terminal 1 - Gmail Watcher:**
```bash
cd C:\Users\PMLS\Documents\GitHub\Personal-Ai_Employe-FTEs
python scripts/gmail_watcher.py
```

**Terminal 2 - Filesystem Watcher:**
```bash
python scripts/filesystem_watcher.py Vault
```

**Terminal 3 - LinkedIn Watcher:**
```bash
python scripts/linkedin_watcher.py Vault --interval 300
```

**Terminal 4 - Orchestrator:**
```bash
python scripts/orchestrator.py Vault --continuous --interval 60
```

---

## ✅ Quick Test Commands

### Test Odoo Connection
```bash
python mcp-servers/odoo-mcp/odoo_mcp_server.py get_summary
```

### Test Social Media
```bash
python mcp-servers/social-mcp/social_mcp_server.py generate_suggestions
```

### Test Twitter
```bash
python mcp-servers/twitter-mcp/twitter_mcp_server.py generate_ideas
```

### Generate CEO Briefing
```bash
python scripts/ceo_briefing_generator.py Vault --days 7
```

### Check Audit Logs
```bash
python scripts/audit_logger.py Vault get_metrics --days 7
```

---

## 📁 Gold Tier Features Checklist

| Feature | Status | Test Command |
|---------|--------|--------------|
| Odoo Accounting | ⏳ Pending | `python mcp-servers/odoo-mcp/odoo_mcp_server.py get_summary` |
| Facebook/Instagram | ⏳ Pending | `python mcp-servers/social-mcp/social_mcp_server.py get_summary` |
| Twitter/X | ⏳ Pending | `python mcp-servers/twitter-mcp/twitter_mcp_server.py get_summary` |
| CEO Briefing | ⏳ Pending | Check `Vault/Briefings/` folder |
| Audit Logging | ⏳ Pending | Check `Vault/Logs/Audit/` folder |
| Ralph Loop | ⏳ Pending | `python scripts/ralph_loop.py Vault "Test"` |

---

## 🐛 Troubleshooting

### Docker Issues
```bash
# Check Docker status
docker info

# Check containers
docker ps -a

# View Odoo logs
docker-compose logs odoo

# Restart Odoo
docker-compose down
docker-compose up -d
```

### Odoo Won't Start
```bash
# Check if port 8069 is in use
netstat -ano | findstr :8069

# Kill the process if needed
taskkill /PID <PID> /F

# Restart containers
docker-compose down -v
docker-compose up -d
```

### MCP Server Errors
- Check `.env` file has correct credentials
- Ensure Odoo is running at http://localhost:8069
- Check Odoo database name matches `.env`

---

## 📊 Gold Tier Demo Flow

1. **Start Odoo** → http://localhost:8069
2. **Create Invoice** → `python mcp-servers/odoo-mcp/odoo_mcp_server.py create_invoice --partner "Test Client" --email "test@example.com" --amount 500 --description "Consulting"`
3. **Log Payment** → `python mcp-servers/odoo-mcp/odoo_mcp_server.py log_payment --invoice_id 1 --amount 500`
4. **Generate Briefing** → `python scripts/ceo_briefing_generator.py Vault --days 7`
5. **Show Dashboard** → Open `Vault/Dashboard.md` in Obsidian

---

## 🎯 Next Steps

1. **Get Meta API Credentials** (for Facebook/Instagram):
   - Go to https://developers.facebook.com
   - Create app → Get Page Access Token
   - Add to `.env`

2. **Configure Gmail API** (if not done):
   - Use existing `credentials.json`
   - Run `python scripts/gmail_watcher.py` to authenticate

3. **Set up LinkedIn** (if not done):
   - Watcher uses Playwright (browser automation)
   - No API credentials needed

---

## 📞 Quick Reference

| Component | Location | Purpose |
|-----------|----------|---------|
| Odoo | http://localhost:8069 | Accounting/Invoicing |
| MCP Servers | `mcp-servers/` | External integrations |
| Watchers | `scripts/` | Monitor Gmail, WhatsApp, LinkedIn |
| Vault | `Vault/` | Obsidian knowledge base |
| Dashboard | `Vault/Dashboard.md` | Real-time status |
| Briefings | `Vault/Briefings/` | CEO reports |
| Audit Logs | `Vault/Logs/Audit/` | Compliance trail |

---

*Gold Tier - Ready for Demo!* 🎉
