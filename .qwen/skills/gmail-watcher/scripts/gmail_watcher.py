"""
Gmail Watcher Module

Monitors Gmail for new important emails and creates action files in the Needs_Action folder.
Uses Gmail API to fetch messages and convert them into actionable markdown files.

Prerequisites:
1. Enable Gmail API in Google Cloud Console
2. Download credentials.json
3. Run with --authenticate flag first time to generate token.json

Usage:
    python gmail_watcher.py /path/to/vault [--interval 120] [--query "is:unread is:important"]
"""

import sys
import os
import pickle
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from base_watcher import BaseWatcher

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
    print("Warning: Gmail API libraries not installed.")
    print("Install with: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")


class GmailMessage:
    """Represents a Gmail message."""
    
    def __init__(self, message_id: str, thread_id: str, headers: Dict[str, str], 
                 snippet: str, body: str = ""):
        self.message_id = message_id
        self.thread_id = thread_id
        self.headers = headers
        self.snippet = snippet
        self.body = body
        
    @property
    def from_address(self) -> str:
        return self.headers.get('From', 'Unknown')
    
    @property
    def to_address(self) -> str:
        return self.headers.get('To', '')
    
    @property
    def subject(self) -> str:
        return self.headers.get('Subject', 'No Subject')
    
    @property
    def date(self) -> str:
        return self.headers.get('Date', '')
    
    @property
    def has_attachments(self) -> bool:
        return 'attachment' in self.snippet.lower() or self.headers.get('HasAttachments', 'false') == 'true'
    
    def __repr__(self) -> str:
        return f"GmailMessage(from={self.from_address}, subject={self.subject})"


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail for new important emails.
    
    When new emails are detected:
    1. Fetch full message details
    2. Create action file in Needs_Action folder
    3. Track message ID to avoid reprocessing
    """
    
    # OAuth scopes
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, vault_path: str, credentials_path: str = "credentials.json",
                 token_path: str = "token.json", check_interval: int = 120,
                 query: str = "is:unread is:important", max_results: int = 10):
        """
        Initialize the Gmail Watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            credentials_path: Path to OAuth credentials JSON file
            token_path: Path to store/load OAuth token
            check_interval: Seconds between checks (default: 120)
            query: Gmail search query (default: unread + important)
            max_results: Maximum emails to fetch per check (default: 10)
        """
        if not GMAIL_AVAILABLE:
            raise ImportError("Gmail API libraries not installed")
        
        super().__init__(vault_path, check_interval)
        
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.query = query
        self.max_results = max_results
        
        self.service = None
        self.creds = None
        
        # Load credentials
        self._authenticate()
        
        self.logger.info(f"Gmail query: {self.query}")
        self.logger.info(f"Max results per check: {self.max_results}")
    
    def _authenticate(self) -> None:
        """Authenticate with Gmail API."""
        self.creds = None
        
        # Load token if exists
        if self.token_path.exists():
            self.creds = Credentials.from_authorized_user_file(
                self.token_path, self.SCOPES
            )
            self.logger.info(f"Loaded token from {self.token_path}")
        
        # Refresh or get new credentials
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.logger.info("Refreshing expired token...")
                self.creds.refresh(Request())
            else:
                if not self.credentials_path.exists():
                    raise FileNotFoundError(
                        f"Credentials file not found: {self.credentials_path}\n"
                        "Please download credentials.json from Google Cloud Console."
                    )
                
                self.logger.info("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, self.SCOPES
                )
                self.creds = flow.run_local_server(port=0)
            
            # Save token
            self.token_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.token_path, 'w') as f:
                f.write(self.creds.to_json())
            self.logger.info(f"Token saved to {self.token_path}")
        
        # Build service
        self.service = build('gmail', 'v1', credentials=self.creds)
        self.logger.info("Gmail API service initialized")
    
    def check_for_updates(self) -> List[GmailMessage]:
        """
        Check Gmail for new messages.
        
        Returns:
            List of new GmailMessage objects
        """
        new_messages = []
        
        try:
            # Fetch messages
            results = self.service.users().messages().list(
                userId='me',
                q=self.query,
                maxResults=self.max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                self.logger.debug("No messages found")
                return []
            
            # Fetch full details for each message
            for msg in messages:
                if self.is_processed(msg['id']):
                    self.logger.debug(f"Skipping already processed: {msg['id']}")
                    continue
                
                # Get full message
                full_msg = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()
                
                # Extract headers
                headers = {}
                payload = full_msg.get('payload', {})
                for header in payload.get('headers', []):
                    headers[header['name']] = header['value']
                
                # Get snippet
                snippet = full_msg.get('snippet', '')
                
                # Try to get body
                body = self._extract_body(payload)
                
                # Create message object
                gmail_msg = GmailMessage(
                    message_id=msg['id'],
                    thread_id=full_msg.get('threadId', ''),
                    headers=headers,
                    snippet=snippet,
                    body=body
                )
                
                new_messages.append(gmail_msg)
                self.mark_processed(msg['id'])
            
            if new_messages:
                self.logger.info(f"Found {len(new_messages)} new message(s)")
            
        except HttpError as error:
            self.logger.error(f"Gmail API error: {error}")
            if error.resp.status == 401:
                self.logger.info("Token expired, re-authenticating...")
                self._authenticate()
        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
        
        return new_messages
    
    def _extract_body(self, payload: Dict) -> str:
        """Extract email body from payload."""
        body = ""
        
        # Try multipart
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    body = self._decode_body(part['body'].get('data', ''))
                    break
                elif part['mimeType'] == 'text/html':
                    body = self._decode_body(part['body'].get('data', ''))
        # Try single part
        elif 'body' in payload:
            body = self._decode_body(payload['body'].get('data', ''))
        
        # Decode base64
        if body:
            import base64
            try:
                body = base64.urlsafe_b64decode(body).decode('utf-8')
            except:
                pass
        
        return body[:2000]  # Limit body length
    
    def _decode_body(self, data: str) -> str:
        """Decode base64 encoded body data."""
        if not data:
            return ""
        return data
    
    def create_action_file(self, message: GmailMessage) -> Optional[Path]:
        """
        Create an action file for a Gmail message.
        
        Args:
            message: The GmailMessage to create an action file for
            
        Returns:
            Path to the created action file
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_subject = "".join(c for c in message.subject if c.isalnum() or c in ' -_')[:50]
            filename = f"EMAIL_{timestamp}_{safe_subject}.md"
            filepath = self.needs_action / filename
            
            # Determine priority
            priority = "high" if "important" in self.query.lower() else "normal"
            
            content = f"""---
type: email
from: {message.from_address}
to: {message.to_address}
subject: {message.subject}
date: {message.date}
message_id: {message.message_id}
thread_id: {message.thread_id}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
has_attachments: {message.has_attachments}
---

# Email: {message.subject}

## Sender Information
- **From:** {message.from_address}
- **To:** {message.to_address}
- **Date:** {message.date}

## Email Content

{message.snippet}

{message.body if message.body else "*Full content not available*"}

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
- [ ] Add to calendar if meeting

## AI Analysis

```
Add analysis here...
```

## Notes

```
Add notes here...
```

---
*Created by GmailWatcher v0.1 (Silver Tier)*
"""
            
            filepath.write_text(content, encoding='utf-8')
            
            # Create metadata file
            self.create_metadata_file(filepath, {
                'message_id': message.message_id,
                'thread_id': message.thread_id,
                'from': message.from_address,
                'subject': message.subject,
                'has_attachments': message.has_attachments
            })
            
            self.logger.info(f"Created action file: {filename}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None


def authenticate_only(vault_path: str, credentials_path: str, token_path: str) -> None:
    """Run authentication only to generate token."""
    print("Gmail Authentication")
    print("=" * 40)
    print(f"Credentials: {credentials_path}")
    print(f"Token will be saved to: {token_path}")
    print()
    
    watcher = GmailWatcher(
        vault_path=vault_path,
        credentials_path=credentials_path,
        token_path=token_path,
        check_interval=120
    )
    
    print()
    print("Authentication successful!")
    print(f"Token saved to: {token_path}")
    print()
    print("You can now run the watcher without --authenticate flag.")


def main():
    """Main entry point for the Gmail Watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Gmail Watcher - Monitor Gmail for new important emails'
    )
    parser.add_argument(
        'vault_path',
        help='Path to your Obsidian vault'
    )
    parser.add_argument(
        '--authenticate',
        action='store_true',
        help='Run authentication only (first-time setup)'
    )
    parser.add_argument(
        '--credentials',
        default='credentials.json',
        help='Path to OAuth credentials JSON file'
    )
    parser.add_argument(
        '--token',
        default='token.json',
        help='Path to store/load OAuth token'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=120,
        help='Seconds between checks (default: 120)'
    )
    parser.add_argument(
        '--query',
        default='is:unread is:important',
        help='Gmail search query (default: is:unread is:important)'
    )
    parser.add_argument(
        '--max-results',
        type=int,
        default=10,
        help='Max emails per check (default: 10)'
    )
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {args.vault_path}")
        sys.exit(1)
    
    # Check if credentials exist
    if not Path(args.credentials).exists():
        print(f"Error: Credentials file not found: {args.credentials}")
        print()
        print("To set up Gmail Watcher:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project and enable Gmail API")
        print("3. Create OAuth 2.0 credentials (Desktop app)")
        print("4. Download credentials.json to your scripts folder")
        sys.exit(1)
    
    # Authenticate only mode
    if args.authenticate:
        authenticate_only(
            str(vault_path),
            args.credentials,
            args.token
        )
        return
    
    # Create and run watcher
    try:
        watcher = GmailWatcher(
            str(vault_path),
            credentials_path=args.credentials,
            token_path=args.token,
            check_interval=args.interval,
            query=args.query,
            max_results=args.max_results
        )
        
        print(f"[Gmail Watcher] Starting...")
        print(f"   Vault: {vault_path}")
        print(f"   Query: {args.query}")
        print(f"   Interval: {args.interval}s")
        print(f"   Max Results: {args.max_results}")
        print(f"")
        print(f"   Monitoring Gmail for new important emails...")
        print(f"   Press Ctrl+C to stop.")
        print(f"")
        
        watcher.run()
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print(f"\n\n[Gmail Watcher] Stopped.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
