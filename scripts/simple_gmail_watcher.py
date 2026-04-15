"""
Simple Gmail Watcher - Creates approval files automatically
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
    print("[ERROR] Install Gmail API: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)

# Setup
PROJECT_ROOT = Path(__file__).parent.parent
VAULT = PROJECT_ROOT / 'Vault'
NEEDS_ACTION = VAULT / 'Needs_Action'
PENDING_APPROVAL = VAULT / 'Pending_Approval'
LOGS = VAULT / 'Logs'
CREDENTIALS = PROJECT_ROOT / 'credentials.json'
TOKEN = PROJECT_ROOT / 'token.json'

# Ensure folders exist
for folder in [NEEDS_ACTION, PENDING_APPROVAL, LOGS]:
    folder.mkdir(parents=True, exist_ok=True)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS / f'{datetime.now().strftime("%Y-%m-%d")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('GmailWatcher')

# Gmail setup
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
service = None
processed_ids = set()

def authenticate():
    """Authenticate with Gmail."""
    global service
    
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS, SCOPES)
            creds = flow.run_local_server(port=0)
            with open(TOKEN, 'w') as f:
                f.write(creds.to_json())
    
    service = build('gmail', 'v1', credentials=creds)
    logger.info("Gmail authenticated!")

def needs_reply(subject: str, snippet: str, from_addr: str) -> bool:
    """Check if email needs reply."""
    text = (subject + ' ' + snippet).lower()
    
    # Reply keywords
    if any(kw in text for kw in ['please reply', 'please respond', 'need help', 'question', 'confirm', 'urgent', 'asap']):
        return True
    
    # Notification check
    if any(kw in from_addr.lower() for kw in ['no-reply', 'noreply', 'notification']):
        return False
    
    return True

def create_approval(sender_email: str, subject: str):
    """Create approval file in Pending_Approval."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    safe_id = sender_email.split('@')[0][:20]
    filename = f"APPROVAL_send_email_{safe_id}_{timestamp}.md"
    filepath = PENDING_APPROVAL / filename
    
    expires = (datetime.now() + timedelta(hours=24)).isoformat()
    
    content = f"""---
type: approval_request
action: send_email
to: {sender_email}
subject: Re: {subject}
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
| **Subject** | Re: {subject} |

## Reason

Email requires a reply.

## Instructions

### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.

## Deadline

Expires: **{datetime.fromisoformat(expires).strftime("%Y-%m-%d %I:%M %p")}**

---
*Created by GmailWatcher v0.1*
"""
    
    filepath.write_text(content, encoding='utf-8')
    logger.info(f"✅ APPROVAL CREATED: {filename}")

def create_action_file(email_data: Dict):
    """Create action file in Needs_Action."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    safe_subject = "".join(c for c in email_data['subject'] if c.isalnum() or c in ' -_')[:50]
    filename = f"EMAIL_{timestamp}_{safe_subject}.md"
    filepath = NEEDS_ACTION / filename
    
    needs_reply_flag = needs_reply(email_data['subject'], email_data['snippet'], email_data['from'])
    
    content = f"""---
type: email
from: {email_data['from']}
subject: {email_data['subject']}
received: {datetime.now().isoformat()}
needs_reply: {needs_reply_flag}
---

# Email: {email_data['subject']}

**From:** {email_data['from']}  
**Date:** {email_data['date']}

## Content

{email_data['snippet']}

## Actions

- [ ] Reply to sender
- [ ] Archive

---
*GmailWatcher v0.1*
"""
    
    filepath.write_text(content, encoding='utf-8')
    logger.info(f"✅ ACTION FILE CREATED: {filename}")
    
    # CREATE APPROVAL if reply needed
    if needs_reply_flag:
        sender_email = email_data['from']
        if '<' in sender_email:
            sender_email = sender_email.split('<')[1].strip('>')
        create_approval(sender_email, email_data['subject'])
    
    return needs_reply_flag

def check_emails():
    """Check Gmail for new emails."""
    try:
        results = service.users().messages().list(
            userId='me',
            q='is:unread is:important',
            maxResults=10
        ).execute()
        
        messages = results.get('messages', [])
        new_count = 0
        
        for msg in messages:
            if msg['id'] in processed_ids:
                continue
            
            full_msg = service.users().messages().get(
                userId='me', id=msg['id'], format='full'
            ).execute()
            
            headers = {h['name']: h['value'] for h in full_msg['payload'].get('headers', [])}
            
            email_data = {
                'id': msg['id'],
                'from': headers.get('From', 'Unknown'),
                'subject': headers.get('Subject', 'No Subject'),
                'date': headers.get('Date', ''),
                'snippet': full_msg.get('snippet', '')
            }
            
            create_action_file(email_data)
            processed_ids.add(msg['id'])
            new_count += 1
        
        if new_count > 0:
            logger.info(f"📧 Found {new_count} new email(s)")
        
    except Exception as e:
        logger.error(f"Error checking emails: {e}")

def main():
    """Main loop."""
    if not CREDENTIALS.exists():
        logger.error(f"credentials.json not found: {CREDENTIALS}")
        sys.exit(1)
    
    authenticate()
    
    logger.info("=" * 60)
    logger.info("GMAIL WATCHER - SILVER TIER")
    logger.info("Creating approval files for emails needing reply")
    logger.info("=" * 60)
    
    try:
        while True:
            check_emails()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("\nStopped by user")

if __name__ == "__main__":
    main()
