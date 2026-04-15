"""
HITL (Human-in-the-Loop) Approval Helper

Creates approval request files for sensitive actions.
Call this when a sensitive action is detected.

Usage:
    python hitl_approval.py Vault send_email --to client@example.com --subject "Invoice" --reason "New client"
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('HITLApproval')


def create_approval_request(
    vault_path: str,
    action_type: str,
    reason: str = "",
    expires_in_hours: int = 24,
    **kwargs
) -> Optional[Path]:
    """Create an approval request file in Pending_Approval folder."""
    try:
        vault = Path(vault_path)
        pending_approval = vault / 'Pending_Approval'
        pending_approval.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        safe_id = kwargs.get('to', kwargs.get('recipient', 'request'))[:30]
        safe_id = "".join(c for c in safe_id if c.isalnum() or c in ' -_')
        filename = f"APPROVAL_{action_type}_{safe_id}_{timestamp}.md"
        filepath = pending_approval / filename
        
        # Calculate expiration
        expires = (datetime.now() + timedelta(hours=expires_in_hours)).isoformat()
        
        # Build content
        content = build_approval_content(action_type, kwargs, reason, expires)
        
        # Write file
        filepath.write_text(content, encoding='utf-8')
        
        logger.info(f"Created approval request: {filename}")
        log_action(vault, "approval_created", str(filepath), {'type': action_type})
        
        print(f"[OK] Created: {filename}")
        return filepath
        
    except Exception as e:
        logger.error(f"Error creating approval request: {e}")
        return None


def build_approval_content(action_type: str, data: Dict, reason: str, expires: str) -> str:
    """Build markdown content for approval request."""
    
    # Build details table
    details_lines = ["| Field | Value |", "|-------|-------|"]
    details_lines.append(f"| **Action Type** | {action_type.replace('_', ' ').title()} |")
    
    for key, value in data.items():
        if isinstance(value, (str, int, float, bool)) and key not in ['body', 'content']:
            label = key.replace('_', ' ').title()
            details_lines.append(f"| **{label}** | {value} |")
    
    details_table = '\n'.join(details_lines)
    
    content = f"""---
type: approval_request
action: {action_type}
created: {datetime.now().isoformat()}
expires: {expires}
status: pending
"""
    
    # Add fields to frontmatter
    for key, value in data.items():
        if isinstance(value, (str, int, float, bool)) and key not in ['body']:
            content += f"{key}: {value}\n"
    
    content += f"""---

# Approval Request: {action_type.replace('_', ' ').title()}

## Action Details

{details_table}

## Reason

{reason or "Sensitive action requiring human approval."}

## Instructions

### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.

## Deadline

Expires: **{datetime.fromisoformat(expires).strftime("%Y-%m-%d %I:%M %p")}**

---

## Notes

```
Add notes here...
```

---
*Created by HITL Approval Workflow v0.1*
"""
    
    return content


def log_action(vault_path: Path, action: str, target: str, details: Dict = None) -> None:
    """Log an action to the audit log."""
    logs_dir = vault_path / 'Logs'
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = logs_dir / f"{datetime.now().strftime('%Y-%m-%d')}_approval.json"
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action': action,
        'target': target,
        'details': details or {}
    }
    
    try:
        if log_file.exists():
            logs = json.loads(log_file.read_text())
        else:
            logs = []
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))
    except Exception as e:
        logger.error(f"Error writing log: {e}")


def get_pending_requests(vault_path: str) -> list:
    """Get all pending approval requests."""
    try:
        vault = Path(vault_path)
        pending_approval = vault / 'Pending_Approval'
        
        if not pending_approval.exists():
            return []
        
        files = [f for f in pending_approval.iterdir() 
                if f.is_file() and f.suffix == '.md']
        return sorted(files, key=lambda x: x.stat().st_mtime)
        
    except Exception as e:
        logger.error(f"Error getting pending requests: {e}")
        return []


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python hitl_approval.py <vault_path> <action_type> [options]")
        print()
        print("Examples:")
        print('  python hitl_approval.py Vault send_email --to test@example.com --subject "Test" --reason "Testing"')
        print('  python hitl_approval.py Vault payment --amount 500 --recipient "Client A" --reason "Invoice payment"')
        sys.exit(1)
    
    vault_path = sys.argv[1]
    action_type = sys.argv[2]
    
    # Parse arguments
    kwargs = {}
    reason = ""
    
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--to':
            kwargs['to'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--subject':
            kwargs['subject'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--body':
            kwargs['body'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--amount':
            kwargs['amount'] = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--recipient':
            kwargs['recipient'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--reason':
            reason = sys.argv[i + 1]
            i += 2
        else:
            i += 1
    
    create_approval_request(vault_path, action_type, reason, **kwargs)
