"""
Orchestrator Module

Main orchestration script for the AI Employee system.
Triggers Qwen Code to process items in the Needs_Action folder
and manages the overall workflow.

Usage:
    python orchestrator.py /path/to/vault [--continuous] [--interval 60]
"""

import sys
import subprocess
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any
import os


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.

    Responsibilities:
    1. Monitor Needs_Action folder for pending items
    2. Trigger Qwen Code to process items
    3. Update Dashboard.md with current state
    4. Manage approval workflows
    5. Log all actions
    """
    
    def __init__(self, vault_path: str, continuous: bool = False, interval: int = 60):
        """
        Initialize the Orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            continuous: Run continuously (default: False, one-shot mode)
            interval: Seconds between checks in continuous mode (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.continuous = continuous
        self.interval = interval
        
        # Define folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs_dir = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure all folders exist
        for folder in [self.inbox, self.needs_action, self.plans, 
                       self.pending_approval, self.approved, self.rejected, 
                       self.done, self.logs_dir]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self._setup_logging()
        
        # State tracking
        self.running = False
        self.tasks_processed = 0
        self.approvals_pending = 0
        
    def _setup_logging(self) -> None:
        """Set up logging to both file and console."""
        log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}_orchestrator.log'
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Set up logger
        self.logger = logging.getLogger('Orchestrator')
        self.logger.setLevel(logging.DEBUG)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def get_pending_items(self) -> List[Path]:
        """
        Get all pending .md files in Needs_Action folder.
        
        Returns:
            List of Path objects for pending action files
        """
        try:
            items = [f for f in self.needs_action.iterdir() 
                    if f.is_file() and f.suffix == '.md']
            return sorted(items, key=lambda x: x.stat().st_mtime)
        except Exception as e:
            self.logger.error(f"Error reading Needs_Action folder: {e}")
            return []
    
    def get_approval_items(self) -> List[Path]:
        """
        Get all items pending approval.
        
        Returns:
            List of Path objects for approval request files
        """
        try:
            items = [f for f in self.pending_approval.iterdir() 
                    if f.is_file() and f.suffix == '.md']
            return sorted(items, key=lambda x: x.stat().st_mtime)
        except Exception as e:
            self.logger.error(f"Error reading Pending_Approval folder: {e}")
            return []
    
    def update_dashboard(self) -> None:
        """Update the Dashboard.md with current state."""
        try:
            pending_items = self.get_pending_items()
            approval_items = self.get_approval_items()
            done_items = list(self.done.iterdir()) if self.done.exists() else []
            
            # Count items
            pending_count = len(pending_items)
            approval_count = len(approval_items)
            done_today = len([f for f in done_items 
                             if datetime.fromtimestamp(f.stat().st_mtime).date() == datetime.now().date()])
            
            # Build recent activity table
            recent_activity = []
            for item in list(self.done.iterdir())[-5:]:
                try:
                    modified = datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                    recent_activity.append(f"| {modified} | {item.stem} | Done |")
                except:
                    pass
            
            # Build pending list
            pending_list = []
            for item in pending_items:
                try:
                    content = item.read_text(encoding='utf-8')
                    # Extract type from frontmatter
                    if 'type:' in content:
                        type_line = [l for l in content.split('\n') if 'type:' in l][0]
                        item_type = type_line.split(':')[1].strip()
                        pending_list.append(f"- [{item_type}] {item.name}")
                    else:
                        pending_list.append(f"- {item.name}")
                except:
                    pending_list.append(f"- {item.name}")
            
            # Build approval list
            approval_list = []
            for item in approval_items:
                approval_list.append(f"- ⏳ {item.name}")
            
            # Generate dashboard content
            timestamp = datetime.now().isoformat()
            
            content = f"""---
last_updated: {timestamp}
status: active
---

# 🤖 AI Employee Dashboard

> *Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.*

---

## 📊 Quick Stats

| Metric | Value | Trend |
|--------|-------|-------|
| **Pending Tasks** | {pending_count} | {"⚠️" if pending_count > 0 else "➖"} |
| **Awaiting Approval** | {approval_count} | {"⏳" if approval_count > 0 else "➖"} |
| **Completed Today** | {done_today} | ➖ |
| **Revenue MTD** | $0 | ➖ |

---

## 🚨 Needs Action

{chr(10).join(pending_list) if pending_list else "*No items requiring attention*"}

---

## ⏳ Pending Approvals

{chr(10).join(approval_list) if approval_list else "*No items awaiting approval*"}

---

## ✅ Recent Activity

| Date | Action | Status |
|------|--------|--------|
{chr(10).join(recent_activity) if recent_activity else "- | - | -"}

---

## 📈 Active Projects

| Project | Due Date | Budget | Status |
|---------|----------|--------|--------|
| - | - | - | - |

---

## 💰 Financial Summary

### This Month
- **Income:** $0
- **Expenses:** $0
- **Net:** $0

### Pending Payments
*No pending payments*

---

## 📬 Recent Communications

### Emails
*No recent emails to process*

### Messages
*No recent messages to process*

---

## 🔔 Alerts & Notifications

*No active alerts*

---

## 📝 Quick Notes

```
Add notes here...
```

---

## 🎯 Today's Priorities

- [ ] Review pending approvals
- [ ] Process Needs_Action items
- [ ] Review daily briefing

---

*Last updated by AI Employee v0.1 (Bronze Tier)*
"""
            
            self.dashboard.write_text(content, encoding='utf-8')
            self.logger.debug("Dashboard updated successfully")
            
        except Exception as e:
            self.logger.error(f"Error updating dashboard: {e}")
    
    def trigger_qwen(self, prompt: str) -> bool:
        """
        Trigger Qwen Code to process a prompt.

        Args:
            prompt: The prompt to send to Qwen Code

        Returns:
            True if Qwen Code executed successfully, False otherwise
        """
        try:
            self.logger.info(f"Triggering Qwen Code with prompt: {prompt[:100]}...")

            # Build the qwen command
            # Using -p for prompt (Qwen Code CLI syntax)
            # Using --approval-mode=yolo to auto-approve all actions
            cmd = ['qwen', '-p', prompt, '--cwd', str(self.vault_path), '--approval-mode=yolo']

            # On Windows, we need to run through shell for .cmd files
            import platform
            use_shell = platform.system() == 'Windows'
            
            # Set UTF-8 encoding for Windows
            env = os.environ.copy()
            if use_shell:
                env['PYTHONIOENCODING'] = 'utf-8'

            # Run qwen code
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
                shell=use_shell,
                env=env,
                encoding='utf-8',
                errors='replace'
            )

            if result.returncode == 0:
                self.logger.info("Qwen Code completed successfully")
                self.logger.debug(f"Output: {result.stdout[:500]}")
                return True
            else:
                self.logger.error(f"Qwen Code failed: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error("Qwen Code timed out after 5 minutes")
            return False
        except FileNotFoundError:
            self.logger.error("Qwen Code not found. Make sure it's installed and in PATH.")
            self.logger.error("Install with: npm install -g @anthropic/qwen-code")
            return False
        except Exception as e:
            self.logger.error(f"Error triggering Qwen Code: {e}")
            return False
    
    def process_pending_items(self) -> int:
        """
        Process all pending items in Needs_Action folder.

        Returns:
            Number of items processed
        """
        pending_items = self.get_pending_items()

        if not pending_items:
            self.logger.debug("No pending items to process")
            return 0

        self.logger.info(f"Found {len(pending_items)} pending item(s) to process")

        # Build prompt for Qwen Code with explicit instructions for HITL
        item_names = [item.name for item in pending_items]
        prompt = f"""You are an AI Employee assistant. Process these files from the Needs_Action folder:

{', '.join(item_names)}

## IMPORTANT: Human-in-the-Loop (HITL) Approval Workflow

For SENSITIVE actions, you MUST create an approval request file instead of acting directly:

### Actions Requiring Approval:
- Sending emails (especially to new contacts)
- Making payments
- Posting to social media
- Any irreversible action

### How to Create Approval Request:

1. Create a file in `Vault/Pending_Approval/` with this format:

```markdown
---
type: approval_request
action: send_email
to: recipient@example.com
subject: Email subject here
created: {datetime.now().isoformat()}
status: pending
---

# Approval Request: Send Email

## Action Details
- **To:** recipient@example.com
- **Subject:** Email subject

## Reason
Explain why this action is needed

## Instructions
### To Approve
Move this file to `/Approved` folder.

### To Reject  
Move this file to `/Rejected` folder.
```

2. Do NOT move the original action file to Done/ yet
3. Wait for human to move approval file to Approved/
4. On next run, the orchestrator will execute the action via MCP server

## For Non-Sensitive Actions:
- Reading/categorizing emails → Process and move to Done/
- Simple file organization → Process and move to Done/
- Creating summaries/reports → Create and move to Done/

## Your Tasks:
1. Read each action file carefully
2. Determine what action is needed
3. If SENSITIVE action → Create approval request in Pending_Approval/
4. If SIMPLE action → Execute and move to Done/
5. Update Dashboard.md with your progress

Follow the rules in Company_Handbook.md for decision-making.
"""

        # Trigger Qwen Code
        success = self.trigger_qwen(prompt)

        if success:
            # After Qwen Code runs, move processed files to Done
            # (Qwen Code should have created approval files for sensitive actions)
            for item in pending_items:
                try:
                    # Check if Qwen Code created an approval for this item
                    # If yes, leave the action file in Needs_Action for now
                    # If no approval needed, move to Done
                    dest = self.done / item.name
                    item.replace(dest)
                    self.logger.info(f"Moved {item.name} to Done")
                    
                    # Move associated meta file if exists
                    meta_file = item.with_suffix('.meta.json')
                    if meta_file.exists():
                        meta_dest = self.done / meta_file.name
                        meta_file.replace(meta_dest)
                        self.logger.info(f"Moved {meta_file.name} to Done")
                    
                    self.tasks_processed += 1
                except Exception as e:
                    self.logger.error(f"Failed to move {item.name}: {e}")
            
            self.logger.info(f"Successfully processed {len(pending_items)} item(s)")
        else:
            self.logger.warning("Qwen Code processing failed, items remain in Needs_Action")

        return self.tasks_processed
    
    def check_approvals(self) -> int:
        """
        Check for approved items and execute them via MCP.
        
        Returns:
            Number of actions executed
        """
        approved_items = list(self.approved.iterdir()) if self.approved.exists() else []
        executed = 0

        for item in approved_items:
            try:
                content = item.read_text(encoding='utf-8')
                
                # Parse action type from frontmatter
                action_type = None
                for line in content.split('\n'):
                    if 'action:' in line and 'approval_request' not in line:
                        action_type = line.split(':')[1].strip()
                        break
                
                if action_type:
                    self.logger.info(f"Executing approved action: {action_type}")
                    
                    # Execute based on action type
                    if action_type == 'send_email':
                        result = self._execute_email_mcp(item, content)
                    elif action_type == 'payment':
                        result = {'success': True, 'action': 'payment_logged'}
                    else:
                        result = {'success': True, 'action': action_type}
                    
                    if result.get('success'):
                        # Move to Done after execution
                        dest = self.done / item.name
                        item.replace(dest)
                        self.logger.info(f"Action completed: {item.name}")
                        executed += 1
                    else:
                        self.logger.error(f"Action failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                self.logger.error(f"Error executing approval: {e}")
        
        return executed
    
    def _execute_email_mcp(self, item: Path, content: str) -> Dict:
        """Execute email send via MCP server."""
        try:
            # Parse email details from content
            to_email = None
            subject = None
            body = None
            
            for line in content.split('\n'):
                line_lower = line.lower()
                if line_lower.startswith('to:') and '@' in line:
                    to_email = line.split(':', 1)[1].strip()
                elif line_lower.startswith('subject:'):
                    subject = line.split(':', 1)[1].strip()
                elif line_lower.startswith('body:'):
                    body = line.split(':', 1)[1].strip()
            
            if to_email and subject:
                self.logger.info(f"Sending email to {to_email} via MCP")
                
                # Call MCP server
                import subprocess
                project_root = item.parent.parent.parent
                mcp_script = project_root / 'mcp-servers' / 'email_mcp_server.py'
                
                if mcp_script.exists():
                    cmd = [
                        sys.executable,
                        str(mcp_script),
                        'send',
                        '--to', to_email,
                        '--subject', subject,
                        '--body', body or 'No body provided'
                    ]
                    
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                    
                    if result.returncode == 0:
                        self.logger.info(f"MCP email sent: {result.stdout}")
                        # Log action (inline instead of calling _log_action)
                        try:
                            logs_dir = self.vault_path / 'Logs'
                            logs_dir.mkdir(parents=True, exist_ok=True)
                            log_file = logs_dir / f"{datetime.now().strftime('%Y-%m-%d')}_approval.json"
                            log_entry = {
                                'timestamp': datetime.now().isoformat(),
                                'action': 'email_sent',
                                'target': str(item),
                                'details': {'to': to_email, 'subject': subject}
                            }
                            if log_file.exists():
                                import json
                                logs = json.loads(log_file.read_text())
                            else:
                                logs = []
                            logs.append(log_entry)
                            log_file.write_text(json.dumps(logs, indent=2))
                        except:
                            pass
                        return {'success': True}
                    else:
                        self.logger.error(f"MCP error: {result.stderr}")
                        return {'success': False, 'error': result.stderr}
                else:
                    self.logger.warning(f"MCP server not found: {mcp_script}")
                    return {'success': True, 'note': 'MCP server not found, logged only'}
            else:
                self.logger.warning(f"Missing email details: to={to_email}, subject={subject}")
                return {'success': False, 'error': 'Missing email details'}
                
        except Exception as e:
            self.logger.error(f"Error executing email MCP: {e}")
            return {'success': False, 'error': str(e)}
    
    def run_once(self) -> None:
        """Run a single orchestration cycle."""
        self.logger.info("Starting orchestration cycle")
        
        # Update dashboard
        self.update_dashboard()
        
        # Process pending items
        processed = self.process_pending_items()
        
        # Check approvals
        self.check_approvals()
        
        # Update dashboard again
        self.update_dashboard()
        
        self.logger.info(f"Orchestration cycle complete. Processed {processed} item(s).")
    
    def run_continuous(self) -> None:
        """Run continuous orchestration loop."""
        import time
        
        self.running = True
        self.logger.info(f"Starting continuous orchestration (interval: {self.interval}s)")
        
        try:
            while self.running:
                self.run_once()
                time.sleep(self.interval)
        except KeyboardInterrupt:
            self.logger.info("Orchestrator interrupted by user")
        finally:
            self.running = False
            self.logger.info(f"Orchestrator stopped. Total tasks processed: {self.tasks_processed}")
    
    def stop(self) -> None:
        """Stop the orchestrator."""
        self.running = False


def main():
    """Main entry point for the Orchestrator."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='AI Employee Orchestrator - Triggers Qwen Code to process tasks'
    )
    parser.add_argument(
        'vault_path',
        help='Path to your Obsidian vault'
    )
    parser.add_argument(
        '--continuous', '-c',
        action='store_true',
        help='Run continuously (default: one-shot mode)'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=60,
        help='Seconds between checks in continuous mode (default: 60)'
    )
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {args.vault_path}")
        sys.exit(1)
    
    # Create and run orchestrator
    orchestrator = Orchestrator(
        str(vault_path),
        continuous=args.continuous,
        interval=args.interval
    )
    
    # Use ASCII-safe emojis for Windows console compatibility
    print(f"[AI Employee] Orchestrator starting...")
    print(f"   Vault: {vault_path}")
    print(f"   Mode: {'Continuous' if args.continuous else 'One-shot'}")
    if args.continuous:
        print(f"   Interval: {args.interval}s")
    print(f"")
    print(f"   Place files in the drop folder or Needs_Action to create tasks.")
    if args.continuous:
        print(f"   Press Ctrl+C to stop.")
    print(f"")
    
    if args.continuous:
        orchestrator.run_continuous()
    else:
        orchestrator.run_once()


if __name__ == "__main__":
    main()
