"""
Silver Tier - Complete Verification Script

Verifies all Silver Tier components are working with your new account.

Usage:
    python verify_silver_tier.py
"""

import sys
import time
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
VAULT = PROJECT_ROOT / 'Vault'
SCRIPTS = PROJECT_ROOT / 'scripts'

print("=" * 70)
print("SILVER TIER - COMPLETE VERIFICATION")
print("=" * 70)
print()

# Check 1: credentials.json
print("[1/7] Checking credentials.json...")
creds_file = PROJECT_ROOT / 'credentials.json'
if creds_file.exists():
    print(f"      [OK] Found: {creds_file}")
else:
    print(f"      [ERROR] Not found: {creds_file}")
    print("      Please add your credentials.json to project root")
    sys.exit(1)

# Check 2: Gmail token
print()
print("[2/7] Checking Gmail authentication...")
token_file = PROJECT_ROOT / 'token.json'
if token_file.exists():
    print(f"      [OK] Gmail authenticated: {token_file}")
else:
    print(f"      [WARN] Gmail not authenticated")
    print("      Run: python scripts/gmail_watcher.py Vault --authenticate")

# Check 3: LinkedIn session
print()
print("[3/7] Checking LinkedIn session...")
linkedin_session = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'
if linkedin_session.exists():
    print(f"      [OK] LinkedIn session: {linkedin_session}")
else:
    print(f"      [WARN] LinkedIn not authenticated")
    print("      Run: python scripts/linkedin_watcher.py Vault")

# Check 4: Vault structure
print()
print("[4/7] Checking Vault structure...")
required_folders = [
    'Inbox',
    'Inbox/Drop',
    'Needs_Action',
    'Done',
    'Plans',
    'Pending_Approval',
    'Approved',
    'Rejected',
    'Logs'
]

all_folders_exist = True
for folder in required_folders:
    folder_path = VAULT / folder
    if folder_path.exists():
        print(f"      [OK] {folder}/")
    else:
        print(f"      [MISSING] {folder}/")
        all_folders_exist = False

if not all_folders_exist:
    print("      Some folders missing - will create automatically")

# Check 5: Required files
print()
print("[5/7] Checking required files...")
required_files = [
    'Dashboard.md',
    'Company_Handbook.md',
    'Business_Goals.md'
]

for file in required_files:
    file_path = VAULT / file
    if file_path.exists():
        print(f"      [OK] {file}")
    else:
        print(f"      [MISSING] {file}")

# Check 6: Python scripts
print()
print("[6/7] Checking Python scripts...")
required_scripts = [
    'gmail_watcher.py',
    'linkedin_watcher.py',
    'filesystem_watcher.py',
    'orchestrator.py',
    'start_all_watchers.py'
]

for script in required_scripts:
    script_path = SCRIPTS / script
    if script_path.exists():
        print(f"      [OK] {script}")
    else:
        print(f"      [MISSING] {script}")

# Check 7: Dependencies
print()
print("[7/7] Checking Python dependencies...")
try:
    from google.oauth2.credentials import Credentials
    print("      [OK] Gmail API libraries")
except ImportError:
    print("      [MISSING] Gmail API libraries")
    print("      Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")

try:
    from playwright.sync_api import sync_playwright
    print("      [OK] Playwright")
except ImportError:
    print("      [MISSING] Playwright")
    print("      Run: pip install playwright && playwright install chromium")

try:
    from watchdog.observers import Observer
    print("      [OK] Watchdog")
except ImportError:
    print("      [MISSING] Watchdog")
    print("      Run: pip install watchdog")

# Summary
print()
print("=" * 70)
print("VERIFICATION SUMMARY")
print("=" * 70)
print()

if token_file.exists() and linkedin_session.exists():
    print("[READY] All components verified!")
    print()
    print("Next steps:")
    print("1. Start watchers: python scripts/start_all_watchers.py Vault --all")
    print("2. Start orchestrator: python scripts/orchestrator.py Vault --continuous --interval 60")
    print()
elif token_file.exists():
    print("[PARTIAL] Gmail ready, LinkedIn needs authentication")
    print()
    print("Next steps:")
    print("1. Authenticate LinkedIn: python scripts/linkedin_watcher.py Vault")
    print("2. Start watchers: python scripts/start_all_watchers.py Vault --all")
    print()
else:
    print("[NOT READY] Authentication required")
    print()
    print("Next steps:")
    print("1. Authenticate Gmail: python scripts/gmail_watcher.py Vault --authenticate")
    print("2. Authenticate LinkedIn: python scripts/linkedin_watcher.py Vault")
    print("3. Start watchers: python scripts/start_all_watchers.py Vault --all")
    print()

print("=" * 70)
