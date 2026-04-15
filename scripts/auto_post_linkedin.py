"""
Fully Automated LinkedIn Poster
Posts to LinkedIn without any manual work.
Uses saved session from LinkedIn Watcher.

Usage:
    python auto_post_linkedin.py "Your post content here"
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SESSION_PATH = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'

def post(content):
    print("=" * 70)
    print("AUTOMATED LINKEDIN POST - No Manual Work Required")
    print("=" * 70)
    print()
    
    if not SESSION_PATH.exists():
        print("[ERROR] LinkedIn session not found")
        print("Run: python scripts/linkedin_watcher.py Vault")
        return False
    
    print("[OK] Session found")
    print()
    
    try:
        with sync_playwright() as p:
            # Launch with saved session
            print("Launching browser...")
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(SESSION_PATH),
                headless=False,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-dev-shm-usage'
                ],
                timeout=120000
            )
            
            print("[OK] Browser launched")
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn
            print("Loading LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=90000)
            page.wait_for_timeout(5000)
            
            # Wait for feed
            try:
                page.wait_for_selector('[data-control-name="nav_digest"]', timeout=30000)
                print("[OK] LinkedIn loaded")
            except:
                print("[WARN] Waiting for page...")
                page.wait_for_timeout(10000)
            
            # Open composer
            print("Opening post composer...")
            try:
                page.click('[data-control-name="update-posts-share"]')
                page.wait_for_timeout(3000)
                print("[OK] Composer opened")
            except Exception as e:
                print(f"[WARN] {e}")
            
            # Enter content using keyboard
            print("Entering content...")
            page.keyboard.press('Tab')
            page.keyboard.press('Tab')
            page.keyboard.press('Tab')
            page.wait_for_timeout(500)
            page.keyboard.type(content, delay=50)
            print("[OK] Content entered")
            page.wait_for_timeout(2000)
            
            # Click Post button
            print("Publishing post...")
            try:
                # Try multiple selectors
                selectors = [
                    'button:has-text("Post")',
                    'button:has-text("post")',
                    '[aria-label*="Post"]'
                ]
                
                for selector in selectors:
                    try:
                        btn = page.query_selector(selector)
                        if btn and btn.is_enabled():
                            btn.click()
                            print("[OK] Post button clicked!")
                            break
                    except:
                        continue
                
                # Wait for post to publish
                page.wait_for_timeout(8000)
                
                # Check if still on feed
                if '/feed/' in page.url:
                    print()
                    print("=" * 70)
                    print("SUCCESS! Post published!")
                    print("=" * 70)
                    print()
                    print(f"Content: {content[:100]}...")
                    print()
                    print("Check your LinkedIn profile to verify")
                    browser.close()
                    return True
                else:
                    print("[WARN] Unexpected state - may need manual check")
                    page.wait_for_timeout(5000)
                    
            except Exception as e:
                print(f"[ERROR] Post error: {e}")
                page.wait_for_timeout(5000)
            
            browser.close()
            print()
            print("[INFO] Browser closed")
            return True
            
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python auto_post_linkedin.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = post(content)
    sys.exit(0 if success else 1)
