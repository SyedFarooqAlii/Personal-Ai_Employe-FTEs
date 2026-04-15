"""
Gmail Watcher Verification Script

Checks if the Gmail Watcher is properly configured and can connect to Gmail API.
"""

import sys
from pathlib import Path


def check_dependencies():
    """Check if required dependencies are installed."""
    print("Checking dependencies...")
    
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        print("  ✓ Gmail API libraries installed")
        return True
    except ImportError as e:
        print(f"  ✗ Missing dependency: {e}")
        print()
        print("Install with:")
        print("  pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
        return False


def check_credentials(credentials_path: str) -> bool:
    """Check if credentials file exists."""
    print(f"Checking credentials file...")
    
    path = Path(credentials_path)
    if path.exists():
        print(f"  ✓ Found: {path}")
        return True
    else:
        print(f"  ✗ Not found: {path}")
        print()
        print("To get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project and enable Gmail API")
        print("3. Create OAuth 2.0 credentials (Desktop app)")
        print("4. Download credentials.json")
        return False


def check_token(token_path: str) -> bool:
    """Check if token file exists."""
    print(f"Checking token file...")
    
    path = Path(token_path)
    if path.exists():
        print(f"  ✓ Found: {path}")
        return True
    else:
        print(f"  ✗ Not found: {path}")
        print("  (Will be created during first authentication)")
        return True  # Not required yet


def test_authentication(credentials_path: str, token_path: str) -> bool:
    """Test if we can authenticate with Gmail API."""
    print("Testing Gmail API authentication...")
    
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.auth.transport.requests import Request
        
        SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
        
        creds = None
        
        # Load token if exists
        if Path(token_path).exists():
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                print("  → Starting OAuth flow (check browser)...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    credentials_path, SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save token
            with open(token_path, 'w') as f:
                f.write(creds.to_json())
        
        # Test connection
        service = build('gmail', 'v1', credentials=creds)
        
        # Get profile
        profile = service.users().getProfile(userId='me').execute()
        email = profile.get('emailAddress', 'unknown')
        
        print(f"  ✓ Authenticated as: {email}")
        return True
        
    except Exception as e:
        print(f"  ✗ Authentication failed: {e}")
        return False


def main():
    """Run verification checks."""
    print("=" * 50)
    print("Gmail Watcher Verification")
    print("=" * 50)
    print()
    
    # Default paths
    credentials_path = "credentials.json"
    token_path = "token.json"
    
    # Check arguments
    if len(sys.argv) > 1:
        credentials_path = sys.argv[1]
    if len(sys.argv) > 2:
        token_path = sys.argv[2]
    
    results = []
    
    # Run checks
    results.append(("Dependencies", check_dependencies()))
    results.append(("Credentials", check_credentials(credentials_path)))
    results.append(("Token", check_token(token_path)))
    
    if results[0][1] and results[1][1]:
        results.append(("Authentication", test_authentication(credentials_path, token_path)))
    
    # Summary
    print()
    print("=" * 50)
    print("Summary")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓" if result else "✗"
        print(f"  {status} {name}")
    
    print()
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print()
        print("✓ Gmail Watcher is ready!")
        print()
        print("Run with:")
        print(f"  python gmail_watcher.py /path/to/vault")
        return 0
    else:
        print()
        print("✗ Some checks failed. Fix issues before running watcher.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
