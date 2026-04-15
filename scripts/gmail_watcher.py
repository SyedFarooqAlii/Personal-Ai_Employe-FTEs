"""
Gmail Watcher - Silver Tier
Monitors Gmail for new important emails and creates action files.

Usage: python gmail_watcher.py
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Gmail API imports
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google.auth.transport.requests import Request
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
    print("[ERROR] Gmail API libraries not installed")
    print("Install with: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)


class GmailWatcher:
    """Monitor Gmail and create action files for new emails."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, vault_path: str, check_interval: int = 120):
        """
        Initialize Gmail Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks (default: 120)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs_dir = self.vault_path / 'Logs'
        self.credentials_file = self.vault_path.parent / 'credentials.json'
        self.token_file = self.vault_path.parent / 'token.json'
        
        # Ensure folders exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Track processed emails
        self.processed_ids = set()
        
        # Gmail settings
        self.check_interval = check_interval
        self.query = 'is:unread is:important'
        self.max_results = 10
        
        # Authenticate
        self.service = None
        self._authenticate()
        
        self.logger.info(f"Gmail Watcher initialized")
        self.logger.info(f"Query: {self.query}")
        self.logger.info(f"Check interval: {check_interval}s")
    
    def _setup_logging(self):
        """Setup logging to file and console."""
        log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}_gmail.log'
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(formatter)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(formatter)
        
        self.logger = logging.getLogger('GmailWatcher')
        self.logger.setLevel(logging.DEBUG)
        self.logger.addHandler(fh)
        self.logger.addHandler(ch)
    
    def _authenticate(self):
        """Authenticate with Gmail API."""
        self.logger.info("Authenticating with Gmail...")
        
        creds = None
        
        # Load existing token
        if self.token_file.exists():
            creds = Credentials.from_authorized_user_file(self.token_file, self.SCOPES)
            self.logger.info("Loaded existing token")
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                self.logger.info("Refreshing expired token...")
                creds.refresh(Request())
            else:
                if not self.credentials_file.exists():
                    raise FileNotFoundError(
                        f"Credentials file not found: {self.credentials_file}\n"
                        "Please ensure credentials.json is in project root"
                    )
                
                self.logger.info("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save token
            with open(self.token_file, 'w') as f:
                f.write(creds.to_json())
            self.logger.info(f"Token saved to {self.token_file}")
        
        # Build service
        self.service = build('gmail', 'v1', credentials=creds)
        self.logger.info("Gmail API service initialized")
    
    def check_for_emails(self) -> List[Dict[str, Any]]:
        """Check Gmail for new emails."""
        new_emails = []
        
        try:
            # Fetch messages
            results = self.service.users().messages().list(
                userId='me',
                q=self.query,
                maxResults=self.max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                self.logger.debug("No new messages found")
                return []
            
            # Fetch full details for each message
            for msg in messages:
                msg_id = msg['id']
                
                # Skip if already processed
                if msg_id in self.processed_ids:
                    continue
                
                # Get full message
                full_msg = self.service.users().messages().get(
                    userId='me',
                    id=msg_id,
                    format='full'
                ).execute()
                
                # Extract headers
                headers = {}
                payload = full_msg.get('payload', {})
                for header in payload.get('headers', []):
                    headers[header['name']] = header['value']
                
                # Get snippet
                snippet = full_msg.get('snippet', '')
                
                # Extract body
                body = self._extract_body(payload)
                
                email_data = {
                    'id': msg_id,
                    'thread_id': full_msg.get('threadId', ''),
                    'from': headers.get('From', 'Unknown'),
                    'to': headers.get('To', ''),
                    'subject': headers.get('Subject', 'No Subject'),
                    'date': headers.get('Date', ''),
                    'snippet': snippet,
                    'body': body,
                    'has_attachment': 'attachment' in snippet.lower()
                }
                
                new_emails.append(email_data)
                self.processed_ids.add(msg_id)
            
            if new_emails:
                self.logger.info(f"Found {len(new_emails)} new email(s)")
            
        except HttpError as error:
            self.logger.error(f"Gmail API error: {error}")
            if error.resp.status == 401:
                self.logger.info("Token expired, re-authenticating...")
                self._authenticate()
        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
        
        return new_emails
    
    def _extract_body(self, payload: Dict) -> str:
        """Extract email body from payload."""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        import base64
                        body = base64.urlsafe_b64decode(data).decode('utf-8')
                        break
        elif 'body' in payload:
            data = payload['body'].get('data', '')
            if data:
                import base64
                body = base64.urlsafe_b64decode(data).decode('utf-8')
        
        return body[:2000]  # Limit length
    
    def create_action_file(self, email: Dict[str, Any]) -> Path:
        """Create action file for an email, and approval if reply needed."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        safe_subject = "".join(c for c in email['subject'] if c.isalnum() or c in ' -_')[:50]
        filename = f"EMAIL_{timestamp}_{safe_subject}.md"
        filepath = self.needs_action / filename
        
        # Check if email might need a reply
        needs_reply = self._check_needs_reply(email)
        
        content = f"""---
type: email
from: {email['from']}
to: {email['to']}
subject: {email['subject']}
date: {email['date']}
message_id: {email['id']}
thread_id: {email['thread_id']}
received: {datetime.now().isoformat()}
priority: high
status: pending
has_attachments: {email['has_attachment']}
needs_reply: {needs_reply}
---

# Email: {email['subject']}

## Sender Information
- **From:** {email['from']}
- **To:** {email['to']}
- **Date:** {email['date']}
- **Needs Reply:** {"Yes - requires attention" if needs_reply else "No - informational"}

## Email Content

{email['snippet']}

{email['body'] if email['body'] else '*Full content not available*'}

## Suggested Actions

- [ ] Reply to sender{"" if needs_reply else " (if needed)"}
- [ ] Forward to relevant party
- [ ] Archive after processing
- [ ] Add to calendar if meeting

## AI Analysis

```
Analyze this email and determine if a reply is needed.
```

## Notes

```
Add notes here...
```

---
*Created by GmailWatcher v0.1 (Silver Tier)*
"""
        
        filepath.write_text(content, encoding='utf-8')
        
        # If reply needed, create approval request automatically
        if needs_reply:
            self._create_reply_approval(email)
            self.logger.info(f"Created approval request for email needing reply: {email['subject']}")
        
        # Create metadata file
        meta_path = self.needs_action / f"{filename.replace('.md', '.meta.json')}"
        import json
        meta = {
            'created': datetime.now().isoformat(),
            'message_id': email['id'],
            'from': email['from'],
            'subject': email['subject'],
            'has_attachment': email['has_attachment'],
            'needs_reply': needs_reply
        }
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        
        self.logger.info(f"Created action file: {filename}")
        return filepath
    
    def _create_reply_approval(self, email: Dict[str, Any]) -> None:
        """Create approval request for replying to email."""
        try:
            vault = Path(self.vault_path)
            pending_approval = vault / 'Pending_Approval'
            pending_approval.mkdir(parents=True, exist_ok=True)
            
            # Extract sender email
            sender_email = email['from']
            if '<' in sender_email:
                sender_email = sender_email.split('<')[1].strip('>')
            
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_id = sender_email.split('@')[0][:20]
            approval_filename = f"APPROVAL_send_email_{safe_id}_{timestamp}.md"
            approval_filepath = pending_approval / approval_filename
            
            expires = (datetime.now() + timedelta(hours=24)).isoformat()
            
            content = f"""---
type: approval_request
action: send_email
to: {sender_email}
subject: Re: {email['subject']}
created: {datetime.now().isoformat()}
expires: {expires}
status: pending
---

# Approval Request: Send Email Reply

## Action Details

| Field | Value |
|-------|-------|
| **Action Type** | Send Email Reply |
| **To** | {sender_email} |
| **Subject** | Re: {email['subject']} |

## Reason

Email requires a reply. Please review the email in Needs_Action folder and approve this reply.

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
Add notes or approval comments here...
```

---
*Created by GmailWatcher v0.1 (Silver Tier)*
"""
            
            approval_filepath.write_text(content, encoding='utf-8')
            self.logger.info(f"Approval request created: {approval_filename}")
            
        except Exception as e:
            self.logger.error(f"Error creating approval request: {e}")
    
    def _check_needs_reply(self, email: Dict[str, Any]) -> bool:
        """Check if email likely needs a reply."""
        subject = email['subject'].lower()
        snippet = email['snippet'].lower()
        
        # Keywords that suggest a reply is needed
        reply_keywords = [
            'question',
            'please',
            'reply',
            'response',
            'confirm',
            'urgent',
            'asap',
            'when',
            'how',
            'what',
            'where',
            'who',
            'why',
            'can you',
            'could you',
            'would you',
            'request',
            'invoice',
            'payment',
            'order',
            'application',
            'interview',
            'meeting'
        ]
        
        # Check subject and snippet for reply keywords
        for keyword in reply_keywords:
            if keyword in subject or keyword in snippet:
                return True
        
        # Check if it's a direct email (not a notification)
        notification_indicators = [
            'notification',
            'alert',
            'newsletter',
            'digest',
            'no-reply',
            'noreply',
            'automated',
            'do not reply'
        ]
        
        for indicator in notification_indicators:
            if indicator in email['from'].lower() or indicator in subject:
                return False
        
        # Default: might need reply
        return True
    
    def run(self):
        """Run the Gmail Watcher continuously."""
        self.logger.info("Starting Gmail Watcher...")
        print()
        print("=" * 70)
        print("GMAIL WATCHER - SILVER TIER")
        print("=" * 70)
        print()
        print(f"Vault: {self.vault_path}")
        print(f"Checking every {self.check_interval} seconds")
        print(f"Query: {self.query}")
        print()
        print("Monitoring Gmail for new important emails...")
        print("Press Ctrl+C to stop")
        print("=" * 70)
        print()
        
        try:
            while True:
                # Check for new emails
                emails = self.check_for_emails()
                
                # Create action files
                for email in emails:
                    self.create_action_file(email)
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            print()
            print("=" * 70)
            print("Gmail Watcher stopped by user")
            print(f"Total emails processed: {len(self.processed_ids)}")
            print("=" * 70)


def main():
    """Main entry point."""
    # Project root
    project_root = Path(__file__).parent.parent
    vault_path = project_root / 'Vault'
    
    if not vault_path.exists():
        print(f"[ERROR] Vault not found: {vault_path}")
        sys.exit(1)
    
    # Check credentials
    credentials_file = project_root / 'credentials.json'
    if not credentials_file.exists():
        print(f"[ERROR] credentials.json not found in project root")
        print("Please ensure your Gmail credentials.json is in the project root")
        sys.exit(1)
    
    # Create and run watcher
    try:
        watcher = GmailWatcher(
            str(vault_path),
            check_interval=120  # Check every 2 minutes
        )
        watcher.run()
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
