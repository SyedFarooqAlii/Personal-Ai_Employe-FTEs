---
name: linkedin-watcher
description: |
  Monitor LinkedIn for notifications, messages, and engagement.
  Auto-post business content to generate sales leads.
  Uses Playwright for browser automation (similar to WhatsApp watcher).
  
  ⚠️ Note: Be aware of LinkedIn's terms of service for automation.
---

# LinkedIn Watcher Skill

Monitor LinkedIn and auto-post business content for lead generation.

## Prerequisites

### 1. Install Playwright

```bash
pip install playwright
playwright install chromium
```

### 2. LinkedIn Account

- Personal or Business account
- Company page (optional, for business posts)

## Quick Start

### Start Watcher

```bash
python scripts/linkedin_watcher.py Vault
```

### Post Content

```bash
python scripts/linkedin_watcher.py Vault --action post --content "Exciting news about our new service..."
```

### Monitor Notifications

```bash
python scripts/linkedin_watcher.py Vault --monitor notifications --interval 300
```

## Features

### 1. Notification Monitoring

Monitors for:
- New connection requests
- Message notifications
- Post engagement (likes, comments)
- Job alerts (if configured)

### 2. Auto-Posting

Schedule business posts to:
- Personal profile
- Company page
- Relevant groups

### 3. Lead Capture

Detects keywords in messages:
- "pricing"
- "quote"
- "service"
- "interested"
- "demo"

## Configuration

### Command Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--interval` | 300 | Seconds between checks |
| `--action` | monitor | Action: monitor, post, engage |
| `--content` | - | Post content (for --action post) |
| `--session-path` | (auto) | Path to store session |

### Auto-Post Schedule

Configure in `linkedin_config.json`:

```json
{
  "auto_post": true,
  "schedule": "0 9 * * 1,3,5",
  "content_folder": "Vault/LinkedIn_Content/",
  "hashtags": ["#business", "#services", "#hiring"]
}
```

## Content Templates

### Business Post Template

```markdown
---
type: linkedin_post
category: business_update
tone: professional
---

🚀 Exciting News!

We're thrilled to announce [YOUR ANNOUNCEMENT]

Key benefits:
✅ Benefit 1
✅ Benefit 2
✅ Benefit 3

Ready to get started? DM us or visit [LINK]

#YourHashtags
```

### Lead Generation Post

```markdown
---
type: linkedin_post
category: lead_gen
tone: engaging
---

Are you struggling with [PROBLEM]?

We help businesses like yours:
• Solve [PROBLEM]
• Achieve [RESULT]
• Save [TIME/MONEY]

Comment "INFO" below and we'll send you details!

#BusinessSolutions #Growth
```

## Scripts

### linkedin_watcher.py

Main watcher and poster.

```bash
# Monitor notifications
python scripts/linkedin_watcher.py Vault

# Post content
python scripts/linkedin_watcher.py Vault --action post --content "Your post text here"

# Post from file
python scripts/linkedin_watcher.py Vault --action post --file "Vault/LinkedIn_Content/post1.md"
```

### generate_content.py

Generate post ideas.

```bash
python scripts/generate_content.py --topic "business growth" --count 5
```

## Integration with AI Employee

### Workflow

1. **Watcher detects lead** (message with "pricing")
2. **Creates action file** in Needs_Action/
3. **Qwen Code drafts response**
4. **Approval if needed** (new contact)
5. **Post via LinkedIn MCP**

### Lead Capture

```python
from linkedin_watcher import create_lead_action

create_lead_action(
    vault_path="Vault",
    contact_name="John Doe",
    message="What are your pricing options?",
    keywords=["pricing"]
)
```

## Security Notes

- ⚠️ **LinkedIn ToS**: Automation may violate terms
- **Use cautiously**: Personal accounts at risk
- **Consider API**: LinkedIn Marketing API for business
- **Rate limits**: Don't post too frequently
- **Session security**: Store session files securely

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login loop | Clear session, re-authenticate |
| Post fails | Check content length (< 3000 chars) |
| Rate limited | Increase interval between actions |
| Captcha | Complete manually, then retry |

## Best Practices

1. **Warm up account**: Manual activity before automation
2. **Human-like timing**: Random delays between actions
3. **Quality content**: Valuable posts, not just sales
4. **Engage genuinely**: Respond to comments
5. **Monitor analytics**: Track what works
