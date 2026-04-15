---
name: scheduler
description: |
  Scheduler for running periodic tasks via cron (Linux/Mac) or Task Scheduler (Windows).
  Automates daily briefings, weekly audits, and recurring task processing.
  Integrates with AI Employee orchestrator for scheduled AI operations.
---

# Scheduler Skill

Schedule recurring AI Employee tasks.

## Features

- **Cross-platform**: Works on Windows (Task Scheduler), macOS/Linux (cron)
- **Pre-configured tasks**: Daily briefing, weekly audit, task processing
- **Custom schedules**: Define your own recurring tasks
- **Logging**: All scheduled runs are logged

## Quick Start

### Windows (Task Scheduler)

```powershell
# Install scheduled tasks
python scripts/scheduler.py install --platform windows

# List scheduled tasks
python scripts/scheduler.py list

# Remove all scheduled tasks
python scripts/scheduler.py uninstall
```

### macOS/Linux (cron)

```bash
# Install scheduled tasks
python scripts/scheduler.py install --platform unix

# View cron entries
python scripts/scheduler.py list

# Remove cron entries
python scripts/scheduler.py uninstall
```

## Pre-configured Tasks

| Task | Schedule | Description |
|------|----------|-------------|
| Daily Briefing | 8:00 AM | Generate morning briefing |
| Task Processing | Every 5 min | Process Needs_Action items |
| Weekly Audit | Sunday 10 PM | Weekly business audit |
| Dashboard Update | Every 15 min | Update Dashboard.md |

## Custom Schedules

### Add Custom Task

```python
from scheduler import add_task

add_task(
    name="Monthly Report",
    command="python scripts/generate_report.py",
    schedule="0 9 1 * *",  # First of month at 9 AM
    vault_path="/path/to/vault"
)
```

### Schedule Formats

**Cron format:**
```
* * * * *
│ │ │ │ │
│ │ │ │ └─ Day of week (0-7, Sunday=0)
│ │ │ └─── Month (1-12)
│ │ └───── Day of month (1-31)
│ └─────── Hour (0-23)
└───────── Minute (0-59)
```

**Examples:**
- `*/5 * * * *` - Every 5 minutes
- `0 * * * *` - Every hour
- `0 9 * * *` - Daily at 9 AM
- `0 9 * * 1` - Every Monday at 9 AM
- `0 9 1 * *` - First of month at 9 AM

## Scripts

### scheduler.py

Main scheduler module.

```bash
# Install all default tasks
python scripts/scheduler.py install

# Install specific task
python scripts/scheduler.py install --task daily-briefing

# List tasks
python scripts/scheduler.py list

# Run task manually
python scripts/scheduler.py run daily-briefing

# Uninstall
python scripts/scheduler.py uninstall
```

## Task Definitions

### Daily Briefing

Generates morning briefing with:
- Yesterday's completed tasks
- Today's priorities
- Pending approvals
- Upcoming deadlines

### Weekly Audit

Generates weekly report with:
- Revenue summary
- Task completion rate
- Bottleneck analysis
- Proactive suggestions

### Task Processing

Continuous processing:
- Check Needs_Action folder
- Trigger Qwen Code
- Update Dashboard

## Integration with AI Employee

The scheduler triggers the orchestrator:

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Cron/     │────▶│  Scheduler   │────▶│ Orchestrator│
│  Task Sched │     │   Script     │     │             │
└─────────────┘     └──────────────┘     └─────────────┘
```

## Logging

All scheduled runs are logged to:
- `Vault/Logs/scheduler.log`
- System logs (Event Viewer on Windows, syslog on Unix)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Task not running | Check scheduler status, verify paths |
| Permission denied | Run as administrator/root |
| Python not found | Use full path to Python executable |
| Task runs but fails | Check logs for errors |
