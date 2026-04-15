"""
Human-in-the-Loop (HITL) Approval Workflow

Manages approval requests for sensitive actions.
Creates approval files, monitors for approvals, and executes approved actions.

Usage:
    from hitl_approval import create_approval_request, get_approved_items
"""

import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class ActionType(Enum):
    PAYMENT = "payment"
    SEND_EMAIL = "send_email"
    SOCIAL_POST = "social_post"
    FILE_OPERATION = "file_operation"
    API_CALL = "api_call"
    CUSTOM = "custom"


@dataclass
class ApprovalRequest:
    """Represents an approval request."""
    action_type: str
    created: str
    status: str
    details: Dict[str, Any]
    expires: Optional[str] = None
    reason: str = ""
    priority: str = "normal"


class ApprovalWorkflow:
    """Manages the HITL approval workflow."""
    
    def __init__(self, vault_path: str):
        """
        Initialize the approval workflow.
        
        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs_dir = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.pending_approval, self.approved, 
                       self.rejected, self.done, self.logs_dir]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('HITLApproval')
        
        # Track processed requests
        self.processed_ids = set()
    
    def request_approval(self, action_type: str, data: Dict[str, Any],
                         reason: str = "", priority: str = "normal",
                         expires_in_hours: Optional[int] = None) -> Optional[Path]:
        """
        Create an approval request.
        
        Args:
            action_type: Type of action (payment, send_email, etc.)
            data: Action-specific data
            reason: Reason for the action
            priority: Priority level (low, normal, high, urgent)
            expires_in_hours: Hours until expiration (None = no expiry)
            
        Returns:
            Path to created approval file, or None if failed
        """
        try:
            # Calculate expiration
            expires = None
            if expires_in_hours:
                expires = (datetime.now() + timedelta(hours=expires_in_hours)).isoformat()
            
            # Create request
            request = ApprovalRequest(
                action_type=action_type,
                created=datetime.now().isoformat(),
                status="pending",
                details=data,
                expires=expires,
                reason=reason,
                priority=priority
            )
            
            # Generate filename
            safe_type = action_type.replace('_', '-')
            safe_id = self._generate_id(data)
            timestamp = datetime.now().strftime("%Y-%m-%d")
            filename = f"APPROVAL_{safe_type}_{safe_id}_{timestamp}.md"
            filepath = self.pending_approval / filename
            
            # Generate content
            content = self._generate_approval_content(request, filename)
            filepath.write_text(content, encoding='utf-8')
            
            # Log
            self.logger.info(f"Created approval request: {filename}")
            self._log_action("approval_created", str(filepath), asdict(request))
            
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error creating approval request: {e}")
            return None
    
    def _generate_id(self, data: Dict[str, Any]) -> str:
        """Generate a short ID from data."""
        # Use recipient, to, or first value
        for key in ['recipient', 'to', 'name', 'client']:
            if key in data:
                return str(data[key]).replace(' ', '_')[:20]
        
        # Fallback to hash
        return str(hash(str(data)))[:8]
    
    def _generate_approval_content(self, request: ApprovalRequest, filename: str) -> str:
        """Generate markdown content for approval request."""
        # Build details section based on action type
        details_html = self._format_details(request.action_type, request.details)
        
        content = f"""---
type: approval_request
action: {request.action_type}
created: {request.created}
status: {request.status}
priority: {request.priority}
"""
        
        if request.expires:
            content += f"expires: {request.expires}\n"
        
        # Add key details to frontmatter
        for key, value in request.details.items():
            if isinstance(value, (str, int, float, bool)):
                content += f"{key}: {value}\n"
        
        content += f"""---

# Approval Request: {filename.replace('.md', '')}

## Action Details

{details_html}

## Reason

{request.reason or "No reason provided."}

## Instructions

### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.

### To Request Changes
Add a comment in the Notes section below and leave in Pending_Approval.

"""
        
        if request.expires:
            expiry_date = datetime.fromisoformat(request.expires).strftime("%Y-%m-%d %I:%M %p")
            content += f"""
## Deadline

⏰ This request expires on: **{expiry_date}**

If not approved by then, it will be automatically rejected.

"""
        
        content += """
## Notes

```
Add notes or questions here...
```

---
*Created by HITL Approval Workflow v0.1 (Silver Tier)*
"""
        
        return content
    
    def _format_details(self, action_type: str, details: Dict[str, Any]) -> str:
        """Format details as markdown table."""
        lines = ["| Field | Value |", "|-------|-------|"]
        
        type_labels = {
            'payment': 'Payment',
            'send_email': 'Email',
            'social_post': 'Social Media Post',
            'file_operation': 'File Operation',
            'api_call': 'API Call'
        }
        
        # Add action type label
        lines.append(f"| **Action Type** | {type_labels.get(action_type, action_type)} |")
        
        # Add details
        for key, value in details.items():
            label = key.replace('_', ' ').title()
            if isinstance(value, list):
                value = ', '.join(str(v) for v in value)
            lines.append(f"| **{label}** | {value} |")
        
        return '\n'.join(lines)
    
    def get_pending_requests(self) -> List[Path]:
        """Get all pending approval requests."""
        try:
            files = [f for f in self.pending_approval.iterdir() 
                    if f.is_file() and f.suffix == '.md']
            return sorted(files, key=lambda x: x.stat().st_mtime)
        except Exception as e:
            self.logger.error(f"Error getting pending requests: {e}")
            return []
    
    def get_approved_items(self) -> List[Path]:
        """Get all approved items ready for execution."""
        try:
            files = [f for f in self.approved.iterdir() 
                    if f.is_file() and f.suffix == '.md']
            return sorted(files, key=lambda x: x.stat().st_mtime)
        except Exception as e:
            self.logger.error(f"Error getting approved items: {e}")
            return []
    
    def check_expirations(self) -> List[Path]:
        """Check for expired requests and move to Rejected."""
        expired = []
        
        for request_file in self.get_pending_requests():
            try:
                content = request_file.read_text(encoding='utf-8')
                
                # Parse frontmatter for expires
                if 'expires:' in content:
                    for line in content.split('\n'):
                        if 'expires:' in line:
                            expires_str = line.split(':')[1].strip()
                            expires = datetime.fromisoformat(expires_str)
                            
                            if datetime.now() > expires:
                                # Move to rejected
                                dest = self.rejected / request_file.name
                                request_file.replace(dest)
                                expired.append(dest)
                                self._log_action("approval_expired", str(request_file))
                                self.logger.info(f"Expired approval moved to Rejected: {request_file.name}")
                            break
            except Exception as e:
                self.logger.debug(f"Error checking expiration for {request_file}: {e}")
        
        return expired
    
    def execute_approved_action(self, action_file: Path) -> Dict[str, Any]:
        """
        Execute an approved action.
        
        Args:
            action_file: Path to approved action file
            
        Returns:
            Result dictionary with success status and any output
        """
        try:
            content = action_file.read_text(encoding='utf-8')
            
            # Parse action type from frontmatter
            action_type = None
            for line in content.split('\n'):
                if 'action:' in line and 'approval_request' not in line:
                    action_type = line.split(':')[1].strip()
                    break
            
            if not action_type:
                return {'success': False, 'error': 'Could not determine action type'}
            
            # Log execution
            self._log_action("action_executing", str(action_file), {'type': action_type})
            
            # In a full implementation, this would trigger MCP servers
            # For now, just log and return success
            self.logger.info(f"Executing approved action: {action_type}")
            
            return {'success': True, 'action_type': action_type}
            
        except Exception as e:
            self.logger.error(f"Error executing action: {e}")
            return {'success': False, 'error': str(e)}
    
    def complete_action(self, action_file: Path) -> bool:
        """Move completed action to Done folder."""
        try:
            dest = self.done / action_file.name
            action_file.replace(dest)
            self._log_action("action_completed", str(dest))
            self.logger.info(f"Action completed: {action_file.name}")
            return True
        except Exception as e:
            self.logger.error(f"Error completing action: {e}")
            return False
    
    def _log_action(self, action: str, target: str, details: Dict = None) -> None:
        """Log an action to the audit log."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'target': target,
            'details': details or {}
        }
        
        log_file = self.logs_dir / f"{datetime.now().strftime('%Y-%m-%d')}_approval.json"
        
        # Append to log file
        try:
            if log_file.exists():
                logs = json.loads(log_file.read_text())
            else:
                logs = []
            logs.append(log_entry)
            log_file.write_text(json.dumps(logs, indent=2))
        except Exception as e:
            self.logger.error(f"Error writing log: {e}")


# Convenience functions
def create_approval_request(vault_path: str, action_type: str, 
                            data: Dict[str, Any], **kwargs) -> Optional[Path]:
    """Create an approval request."""
    workflow = ApprovalWorkflow(vault_path)
    return workflow.request_approval(action_type, data, **kwargs)


def get_pending_requests(vault_path: str) -> List[Path]:
    """Get pending approval requests."""
    workflow = ApprovalWorkflow(vault_path)
    return workflow.get_pending_requests()


def get_approved_items(vault_path: str) -> List[Path]:
    """Get approved items ready for execution."""
    workflow = ApprovalWorkflow(vault_path)
    return workflow.get_approved_items()


if __name__ == "__main__":
    # Test the workflow
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python hitl_approval.py <vault_path> [command]")
        print("Commands: status, test-request, check-expiry")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "status"
    
    workflow = ApprovalWorkflow(vault_path)
    
    if command == "status":
        pending = workflow.get_pending_requests()
        approved = workflow.get_approved_items()
        print(f"Pending approvals: {len(pending)}")
        print(f"Approved items: {len(approved)}")
        
    elif command == "test-request":
        filepath = workflow.request_approval(
            action_type="payment",
            data={"amount": 100, "recipient": "Test Client"},
            reason="Test approval request",
            expires_in_hours=24
        )
        if filepath:
            print(f"Created: {filepath}")
        
    elif command == "check-expiry":
        expired = workflow.check_expirations()
        print(f"Expired requests: {len(expired)}")
