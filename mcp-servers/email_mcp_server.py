"""
Email MCP Server - Silver Tier

Sends emails via Gmail API.
This is a simple MCP server implementation for Silver Tier.

Usage:
    python email_mcp_server.py send --to client@example.com --subject "Test" --body "Hello"
"""

import sys
import base64
import logging
from pathlib import Path
from email.mime.text import MIMEText
from typing import Dict, Any

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
    print("[ERROR] Gmail API libraries not installed")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('EmailMCP')


class EmailMCPServer:
    """Email MCP Server for sending emails."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.send']
    
    def __init__(self, credentials_file: str, token_file: str):
        self.credentials_file = Path(credentials_file)
        self.token_file = Path(token_file)
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API."""
        creds = None
        
        if self.token_file.exists():
            creds = Credentials.from_authorized_user_file(self.token_file, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            with open(self.token_file, 'w') as f:
                f.write(creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=creds)
        logger.info("Email MCP Server authenticated")
    
    def send_email(self, to: str, subject: str, body: str, **kwargs) -> Dict[str, Any]:
        """Send an email via Gmail API."""
        try:
            # Create message
            message = self._create_message(to, subject, body, **kwargs)
            
            # Send
            result = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            logger.info(f"Email sent to {to}: {result['id']}")
            
            return {
                'success': True,
                'message_id': result['id'],
                'thread_id': result.get('threadId', '')
            }
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _create_message(self, to: str, subject: str, body: str, **kwargs) -> Dict:
        """Create Gmail message."""
        msg = MIMEText(body)
        msg['to'] = to
        msg['subject'] = subject
        
        # Add CC if provided
        if 'cc' in kwargs:
            msg['cc'] = ', '.join(kwargs['cc'])
        
        # Encode
        raw_message = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        
        return {'raw': raw_message}


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python email_mcp_server.py <command> [options]")
        print()
        print("Commands:")
        print("  send --to <email> --subject <subject> --body <body>")
        print()
        print("Example:")
        print('  python email_mcp_server.py send --to test@example.com --subject "Test" --body "Hello"')
        sys.exit(1)
    
    command = sys.argv[1]
    
    # Project paths
    project_root = Path(__file__).parent.parent
    credentials_file = project_root / 'credentials.json'
    token_file = project_root / 'token_email.json'
    
    if not credentials_file.exists():
        print(f"[ERROR] credentials.json not found: {credentials_file}")
        sys.exit(1)
    
    if command == 'send':
        # Parse arguments
        kwargs = {}
        for i in range(2, len(sys.argv), 2):
            if i + 1 < len(sys.argv):
                key = sys.argv[i].replace('--', '')
                kwargs[key] = sys.argv[i + 1]
        
        if 'to' not in kwargs or 'subject' not in kwargs or 'body' not in kwargs:
            print("[ERROR] Missing required arguments: --to, --subject, --body")
            sys.exit(1)
        
        # Send email
        try:
            server = EmailMCPServer(str(credentials_file), str(token_file))
            result = server.send_email(**kwargs)
            
            if result['success']:
                print(f"[OK] Email sent! Message ID: {result['message_id']}")
            else:
                print(f"[ERROR] {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"[ERROR] {e}")
            sys.exit(1)
    
    else:
        print(f"[ERROR] Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    if not GMAIL_AVAILABLE:
        print("[ERROR] Install Gmail API libraries:")
        print("  pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
        sys.exit(1)
    
    main()
