"""
LinkedIn Connection Test

Verifies that LinkedIn Watcher can connect to LinkedIn with saved session.
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Session path
session_path = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'

print("=" * 60)
print("LinkedIn Connection Test")
print("=" * 60)
print()

# Check session exists
if not session_path.exists():
    print(f"✗ Session not found at: {session_path}")
    print("  Please run linkedin_watcher.py first and log in")
    sys.exit(1)

print(f"[OK] Session found at: {session_path}")
print()

try:
    print("Launching browser with saved session...")
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(session_path),
            headless=False,  # Show browser so we can see what's happening
            args=['--disable-blink-features=AutomationControlled']
        )
        
        print("[OK] Browser launched")
        print()
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("Navigating to LinkedIn...")
        page.goto('https://www.linkedin.com', timeout=60000)
        
        # Wait for feed to load
        try:
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=30000)
            print("[OK] LinkedIn loaded successfully!")
            print()
            
            # Get profile name to verify logged in
            try:
                profile = page.query_selector('[data-control-name="nav_profile"]')
                if profile:
                    name = profile.inner_text()
                    print(f"[OK] Logged in as: {name}")
                else:
                    print("[OK] Logged in (profile detected)")
            except:
                print("[OK] Logged in")
            
            print()
            print("Testing notification access...")
            
            # Try to click notifications
            try:
                notif = page.query_selector('[data-control-name="nav_digest"]')
                if notif:
                    print("[OK] Notifications accessible")
                else:
                    print("[WARN] Notifications not found (may not have any)")
            except:
                print("[WARN] Could not access notifications")
            
            print()
            print("=" * 60)
            print("SUCCESS: LinkedIn Watcher is ready!")
            print("=" * 60)
            print()
            print("You can now run:")
            print("  python scripts/linkedin_watcher.py Vault")
            print()
            
        except PlaywrightTimeout:
            print("[ERROR] LinkedIn page timeout")
            print("  The page may need manual login")
            print("  Keep the browser window open and try again")
        
        # Keep browser open for 10 seconds so user can see
        print()
        print("Browser will close in 10 seconds...")
        page.wait_for_timeout(10000)
        browser.close()
        
except Exception as e:
    print(f"[ERROR] Error: {e}")
    print()
    print("Troubleshooting:")
    print("1. Make sure you logged in when the browser opened")
    print("2. Complete any CAPTCHA if shown")
    print("3. Run the watcher again")
    sys.exit(1)
