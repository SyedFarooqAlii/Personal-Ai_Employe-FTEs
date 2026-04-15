---
name: gmail-watcher
description: |
  Monitor Gmail for new important emails and create action files in Obsidian vault.
  Uses Gmail API to fetch unread/important messages and converts them into
  actionable markdown files for AI Employee processing.
---

# Gmail Watcher Skill

Monitor Gmail and create action items for new important emails.

## Prerequisites

### 1. Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json`

### 2. Install Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 3. First-Time Authentication

Run the watcher once to authenticate:

```bash
python scripts/gmail_watcher.py /path/to/vault --authenticate
```

This creates `token.json` with your OAuth credentials.

## Quick Start

### Start Watcher

```bash
python scripts/gmail_watcher.py /path/to/vault
```

### With Custom Settings

```bash
python scripts/gmail_watcher.py /path/to/vault --interval 60 --query "is:unread is:important"
```

## How It Works

1. **Poll Gmail API** every N seconds (default: 120)
2. **Filter messages** by query (default: unread + important)
3. **Create action files** in `Vault/Needs_Action/`
4. **Track processed IDs** to avoid duplicates

## Action File Format

Created files follow this schema:

```markdown
---
type: email
from: sender@example.com
subject: Meeting Tomorrow
received: 2026-02-28T10:30:00
message_id: abc123
priority: high
status: pending
---

## Email Content

{email snippet or full body}

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
```

## Configuration

### Command Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--interval` | 120 | Seconds between checks |
| `--query` | `is:unread is:important` | Gmail search query |
| `--credentials` | `credentials.json` | Path to OAuth credentials |
| `--token` | `token.json` | Path to stored token |
| `--max-results` | 10 | Max emails per check |

### Gmail Search Queries

```
# Unread and important (default)
is:unread is:important

# From specific sender
from:boss@company.com is:unread

# With attachments
has:attachment is:unread

# About specific topic
invoice payment is:unread

# Last 24 hours
newer_than:1d is:unread
```

## Scripts

### gmail_watcher.py

Main watcher script.

```bash
# Basic usage
python scripts/gmail_watcher.py Vault

# Authenticate first time
python scripts/gmail_watcher.py Vault --authenticate

# Custom interval and query
python scripts/gmail_watcher.py Vault --interval 60 --query "is:unread newer_than:1h"
```

### verify.py

Check if watcher is running correctly.

```bash
python scripts/verify.py
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `credentials.json not found` | Download from Google Cloud Console |
| `Token expired` | Delete `token.json` and re-authenticate |
| `No emails found` | Check Gmail query, verify labels |
| `API quota exceeded` | Increase interval between checks |
| `Permission denied` | Enable Gmail API in Google Cloud |

## Security Notes

- Never commit `credentials.json` or `token.json` to git
- Store credentials in secure location
- Use app-specific passwords if 2FA enabled
- Review Gmail API permissions regularly

## Integration with AI Employee

The Gmail Watcher integrates with the AI Employee system:

1. Watcher creates files in `Needs_Action/`
2. Orchestrator triggers Qwen Code to process
3. Qwen Code drafts replies or takes action
4. Sensitive actions go to `Pending_Approval/`
5. Completed emails moved to `Done/`

## Example Output

```
2026-02-28 10:30:00 - GmailWatcher - INFO - Starting GmailWatcher
2026-02-28 10:30:00 - GmailWatcher - INFO - Vault path: /path/to/vault
2026-02-28 10:30:00 - GmailWatcher - INFO - Check interval: 120 seconds
2026-02-28 10:32:00 - GmailWatcher - INFO - Found 3 new item(s) to process
2026-02-28 10:32:00 - GmailWatcher - INFO - Created action file: EMAIL_abc123.md
2026-02-28 10:32:00 - GmailWatcher - INFO - Created action file: EMAIL_def456.md
2026-02-28 10:32:00 - GmailWatcher - INFO - Created action file: EMAIL_ghi789.md
```
