---
name: whatsapp-watcher
description: |
  Monitor WhatsApp Web for new messages containing urgent keywords.
  Uses Playwright MCP for browser automation to access WhatsApp Web.
  Creates action files in Obsidian vault for urgent messages requiring attention.
  
  ⚠️ Note: This uses WhatsApp Web automation. Be aware of WhatsApp's terms of service.
---

# WhatsApp Watcher Skill

Monitor WhatsApp Web for urgent messages and create action items.

## Prerequisites

### 1. Install Playwright

```bash
pip install playwright
playwright install chromium
```

### 2. Understand the Architecture

This skill uses the **browsing-with-playwright** skill for browser automation:

```
WhatsApp Web → Playwright MCP → WhatsApp Watcher → Action Files
```

## Quick Start

### Start Watcher

```bash
python scripts/whatsapp_watcher.py /path/to/vault
```

### With Custom Keywords

```bash
python scripts/whatsapp_watcher.py /path/to/vault --keywords "urgent,asap,invoice,payment,help,emergency"
```

## How It Works

1. **Launch WhatsApp Web** in headless browser
2. **Wait for QR scan** (first time only, session persists)
3. **Scan chat list** for unread messages
4. **Filter by keywords** (urgent, invoice, payment, etc.)
5. **Create action files** in `Vault/Needs_Action/`

## Session Management

### First Run

1. Run the watcher
2. A browser window will open
3. Scan the QR code with your phone
4. Session is saved for future runs

### Session Location

Sessions are stored in:
- Windows: `%APPDATA%\whatsapp_session`
- macOS: `~/Library/Application Support/whatsapp_session`
- Linux: `~/.config/whatsapp_session`

### Clear Session

```bash
rm -rf /path/to/session
```

## Configuration

### Command Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--interval` | 30 | Seconds between checks |
| `--keywords` | `urgent,asap,invoice,payment,help` | Keywords to filter |
| `--session-path` | (auto) | Path to store session |
| `--headless` | false | Run browser headless |

### Keyword Matching

Keywords are case-insensitive and match against:
- Contact name
- Message text
- Group names

## Action File Format

```markdown
---
type: whatsapp
from: +1234567890
chat_name: John Doe
received: 2026-02-28T10:30:00
keywords_matched: urgent, payment
priority: high
status: pending
---

## Message Content

{message text}

## Suggested Actions

- [ ] Reply to sender
- [ ] Take required action
- [ ] Mark as done
```

## Scripts

### whatsapp_watcher.py

Main watcher script.

```bash
# Basic usage
python scripts/whatsapp_watcher.py Vault

# Custom keywords
python scripts/whatsapp_watcher.py Vault --keywords "urgent,asap,help"

# With session path
python scripts/whatsapp_watcher.py Vault --session-path /secure/path
```

### verify.py

Check if WhatsApp Web is accessible.

```bash
python scripts/verify.py
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code keeps appearing | Session not saving - check write permissions |
| No messages detected | Check keywords, verify WhatsApp Web works |
| Browser crashes | Try non-headless mode, update Playwright |
| Rate limited | Increase check interval |
| Login loop | Clear session and re-authenticate |

## Security Notes

- Session files contain authentication tokens
- Store session in secure location
- Don't commit session files to git
- Be aware of WhatsApp's terms of service
- Consider using WhatsApp Business API for production

## Integration with AI Employee

1. Watcher detects urgent WhatsApp messages
2. Creates action files in `Needs_Action/`
3. Orchestrator triggers Qwen Code
4. Qwen Code drafts replies
5. Sensitive replies go to `Pending_Approval/`
6. Approved replies sent via Playwright MCP

## Example Output

```
2026-02-28 10:30:00 - WhatsAppWatcher - INFO - Starting WhatsAppWatcher
2026-02-28 10:30:00 - WhatsAppWatcher - INFO - Session path: /path/to/session
2026-02-28 10:30:05 - WhatsAppWatcher - INFO - WhatsApp Web loaded
2026-02-28 10:30:10 - WhatsAppWatcher - INFO - Found 2 urgent message(s)
2026-02-28 10:30:10 - WhatsAppWatcher - INFO - Created action file: WHATSAPP_john_doe.md
2026-02-28 10:30:10 - WhatsAppWatcher - INFO - Created action file: WHATSAPP_invoice_request.md
```
