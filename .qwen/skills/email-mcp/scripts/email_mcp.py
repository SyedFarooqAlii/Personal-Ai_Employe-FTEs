"""
Email MCP (Model Context Protocol) Module

Send emails via Gmail API with support for attachments, HTML, CC/BCC.
Integrates with HITL approval workflow for sensitive actions.

Usage:
    from email_mcp import send_email, create_draft
"""

import base64
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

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


class EmailMCP:
    """Email MCP server for sending emails via Gmail API."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.send',
              'https://www.googleapis.com/auth/gmail.draft',
              'https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, credentials_path: str = "credentials.json",
                 token_path: str = "token_email.json"):
        """
        Initialize Email MCP.
        
        Args:
            credentials_path: Path to OAuth credentials
            token_path: Path to stored token
        """
        if not GMAIL_AVAILABLE:
            raise ImportError("Gmail API libraries not installed")
        
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.service = None
        self.creds = None
        
        self.logger = logging.getLogger('EmailMCP')
        
        # Rate limiting
        self.emails_sent = 0
        self.last_reset = datetime.now()
        
        self._authenticate()
    
    def _authenticate(self) -> None:
        """Authenticate with Gmail API."""
        self.creds = None
        
        if self.token_path.exists():
            self.creds = Credentials.from_authorized_user_file(
                self.token_path, self.SCOPES
            )
        
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not self.credentials_path.exists():
                    raise FileNotFoundError(
                        f"Credentials not found: {self.credentials_path}"
                    )
                
                self.logger.info("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, self.SCOPES
                )
                self.creds = flow.run_local_server(port=0)
            
            self.token_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.token_path, 'w') as f:
                f.write(self.creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=self.creds)
        self.logger.info("Email MCP authenticated")
    
    def _check_rate_limit(self) -> bool:
        """Check if we're within rate limits."""
        now = datetime.now()
        
        # Reset counter every hour
        if (now - self.last_reset).seconds >= 3600:
            self.emails_sent = 0
            self.last_reset = now
        
        # Limit: 50 emails per hour
        if self.emails_sent >= 50:
            self.logger.warning("Rate limit reached (50/hour)")
            return False
        
        return True
    
    def send(self, to: str, subject: str, body: str,
             cc: List[str] = None, bcc: List[str] = None,
             attachments: List[str] = None, html: bool = False) -> Dict[str, Any]:
        """
        Send an email.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            cc: CC recipients
            bcc: BCC recipients
            attachments: List of attachment file paths
            html: Whether body is HTML
            
        Returns:
            Result dict with success status and message_id
        """
        try:
            # Check rate limit
            if not self._check_rate_limit():
                return {'success': False, 'error': 'Rate limit exceeded'}
            
            # Create message
            message = self._create_message(to, subject, body, cc, bcc, attachments, html)
            
            # Send
            sent_message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            self.emails_sent += 1
            
            result = {
                'success': True,
                'message_id': sent_message['id'],
                'thread_id': sent_message['threadId']
            }
            
            self.logger.info(f"Email sent to {to}: {sent_message['id']}")
            return result
            
        except HttpError as error:
            self.logger.error(f"Gmail API error: {error}")
            return {'success': False, 'error': str(error)}
        except Exception as e:
            self.logger.error(f"Error sending email: {e}")
            return {'success': False, 'error': str(e)}
    
    def _create_message(self, to: str, subject: str, body: str,
                        cc: List[str] = None, bcc: List[str] = None,
                        attachments: List[str] = None,
                        html: bool = False) -> Dict[str, Any]:
        """Create email message."""
        message = MIMEMultipart()
        message['to'] = to
        message['subject'] = subject
        
        if cc:
            message['cc'] = ', '.join(cc)
        
        # Add body
        if html:
            message.attach(MIMEText(body, 'html'))
        else:
            message.attach(MIMEText(body, 'plain'))
        
        # Add attachments
        if attachments:
            for filepath in attachments:
                self._attach_file(message, filepath)
        
        # Encode
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        return {'raw': raw_message}
    
    def _attach_file(self, message: MIMEMultipart, filepath: str) -> None:
        """Attach a file to the message."""
        path = Path(filepath)
        
        if not path.exists():
            self.logger.warning(f"Attachment not found: {filepath}")
            return
        
        with open(path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename="{path.name}"'
        )
        message.attach(part)
        
        self.logger.debug(f"Attached: {filepath}")
    
    def create_draft(self, to: str, subject: str, body: str,
                     cc: List[str] = None, bcc: List[str] = None,
                     attachments: List[str] = None,
                     html: bool = False) -> Dict[str, Any]:
        """
        Create an email draft.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            cc: CC recipients
            bcc: BCC recipients
            attachments: List of attachment file paths
            html: Whether body is HTML
            
        Returns:
            Result dict with draft_id
        """
        try:
            # Create message
            message = self._create_message(to, subject, body, cc, bcc, attachments, html)
            
            # Create draft
            draft = self.service.users().drafts().create(
                userId='me',
                body={'message': message}
            ).execute()
            
            result = {
                'success': True,
                'draft_id': draft['id'],
                'message_id': draft['message']['id']
            }
            
            self.logger.info(f"Draft created: {draft['id']}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error creating draft: {e}")
            return {'success': False, 'error': str(e)}
    
    def send_draft(self, draft_id: str) -> Dict[str, Any]:
        """
        Send a draft email.
        
        Args:
            draft_id: ID of the draft to send
            
        Returns:
            Result dict with success status
        """
        try:
            # Get draft
            draft = self.service.users().drafts().get(
                userId='me',
                id=draft_id
            ).execute()
            
            # Send
            sent_message = self.service.users().messages().send(
                userId='me',
                body=draft['message']
            ).execute()
            
            # Delete draft
            self.service.users().drafts().delete(
                userId='me',
                id=draft_id
            ).execute()
            
            self.emails_sent += 1
            
            result = {
                'success': True,
                'message_id': sent_message['id']
            }
            
            self.logger.info(f"Draft sent: {sent_message['id']}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error sending draft: {e}")
            return {'success': False, 'error': str(e)}
    
    def list_drafts(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """List email drafts."""
        try:
            results = self.service.users().drafts().list(
                userId='me',
                maxResults=max_results
            ).execute()
            
            drafts = results.get('drafts', [])
            return [{'draft_id': d['id']} for d in drafts]
            
        except Exception as e:
            self.logger.error(f"Error listing drafts: {e}")
            return []


# Convenience functions
def send_email(to: str, subject: str, body: str,
               credentials_path: str = "credentials.json",
               **kwargs) -> Dict[str, Any]:
    """Send an email."""
    email = EmailMCP(credentials_path)
    return email.send(to, subject, body, **kwargs)


def create_draft(to: str, subject: str, body: str,
                 credentials_path: str = "credentials.json",
                 **kwargs) -> Dict[str, Any]:
    """Create an email draft."""
    email = EmailMCP(credentials_path)
    return email.create_draft(to, subject, body, **kwargs)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python email_mcp.py <to> <subject> <body> [credentials.json]")
        sys.exit(1)
    
    to = sys.argv[1]
    subject = sys.argv[2]
    body = sys.argv[3]
    credentials = sys.argv[4] if len(sys.argv) > 4 else "credentials.json"
    
    try:
        result = send_email(to, subject, body, credentials_path=credentials)
        if result['success']:
            print(f"Email sent: {result['message_id']}")
        else:
            print(f"Failed: {result['error']}")
    except Exception as e:
        print(f"Error: {e}")
