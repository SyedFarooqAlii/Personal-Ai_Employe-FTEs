---
name: email-mcp
description: |
  Email MCP (Model Context Protocol) server for sending emails via Gmail API.
  Supports sending emails with attachments, HTML content, and CC/BCC.
  Integrates with HITL approval workflow for sensitive sends.
---

# Email MCP Skill

Send emails via Gmail API with MCP server integration.

## Prerequisites

### 1. Enable Gmail API

Same setup as Gmail Watcher:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Gmail API
3. Download `credentials.json`

### 2. Install Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 3. Authenticate

```bash
python scripts/authenticate_email.py
```

## Quick Start

### Send Email

```python
from email_mcp import send_email

send_email(
    to="recipient@example.com",
    subject="Meeting Tomorrow",
    body="Hi, just confirming our meeting tomorrow at 10 AM.",
    cc=["manager@example.com"],
    attachments=["/path/to/document.pdf"]
)
```

### Draft Email (for approval)

```python
from email_mcp import create_draft

draft_id = create_draft(
    to="client@example.com",
    subject="Invoice #1234",
    body="Please find attached your invoice..."
)
```

## Usage

### Basic Email

```python
from email_mcp import send_email

result = send_email(
    to="user@example.com",
    subject="Hello",
    body="This is a test email."
)

if result['success']:
    print(f"Email sent: {result['message_id']}")
```

### HTML Email

```python
send_email(
    to="user@example.com",
    subject="Newsletter",
    body="<h1>Welcome!</h1><p>Here's your newsletter...</p>",
    html=True
)
```

### With Attachments

```python
send_email(
    to="client@example.com",
    subject="Invoice",
    body="Please find attached.",
    attachments=["invoice.pdf", "receipt.png"]
)
```

### CC and BCC

```python
send_email(
    to="primary@example.com",
    cc=["manager@example.com", "team@example.com"],
    bcc=["archive@example.com"],
    subject="Project Update",
    body="Weekly update..."
)
```

## Scripts

### email_mcp.py

Main email sending module.

```python
from email_mcp import EmailMCP

# Initialize
email = EmailMCP(credentials_path="credentials.json")

# Send
result = email.send(
    to="user@example.com",
    subject="Test",
    body="Hello!"
)

# Draft
draft = email.create_draft(
    to="user@example.com",
    subject="Draft",
    body="For review..."
)

# Send draft
email.send_draft(draft['id'])
```

### authenticate_email.py

One-time authentication script.

```bash
python scripts/authenticate_email.py
```

## Integration with AI Employee

### Workflow

1. **AI decides to send email**
2. **Check sensitivity** (new contact, large attachment, etc.)
3. **If sensitive:** Create approval request via HITL
4. **If approved:** Send via Email MCP
5. **Log action** to audit trail

### Example in Qwen Code

```
For email actions:
1. Check Company_Handbook.md for approval thresholds
2. If new recipient or sensitive content:
   - Create approval request in Pending_Approval/
3. If approved or auto-approve:
   - Call email_mcp.send_email()
4. Log to Logs/email_log.json
```

## Security

### Approval Thresholds

| Condition | Auto-Approve | Require Approval |
|-----------|--------------|------------------|
| Known contact, no attachment | ✅ | - |
| New contact | - | ⚠️ |
| Attachment > 5MB | - | ⚠️ |
| Bulk send (>10 recipients) | - | ⚠️ |
| Contains financial info | - | ⚠️ |

### Rate Limiting

```python
# Max emails per hour
MAX_EMAILS_PER_HOUR = 50

# Max recipients per email
MAX_RECIPIENTS = 50
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failed | Re-run authenticate_email.py |
| Quota exceeded | Wait and retry, check Gmail limits |
| Attachment too large | Gmail limit is 25MB |
| Invalid recipient | Check email format |
