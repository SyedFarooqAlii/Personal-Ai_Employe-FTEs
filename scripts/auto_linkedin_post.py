"""
Fully Automated LinkedIn Post Script

Posts to LinkedIn automatically using saved session.
No manual work required.

Usage:
    python auto_linkedin_post.py "Your post content"
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

session_path = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'

def auto_post(content: str):
    """Fully automated LinkedIn post."""
    
    print("=" * 60)
    print("Automated LinkedIn Post")
    print("=" * 60)
    print()
    
    if not session_path.exists():
        print("[ERROR] Session not found - please login first")
        return False
    
    print("[OK] Session found")
    print()
    
    try:
        with sync_playwright() as p:
            # Launch with saved session
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(session_path),
                headless=False,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-features=OptimizationHints'
                ]
            )
            
            print("[OK] Browser launched")
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn
            print("Loading LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=90000)
            page.wait_for_timeout(5000)
            
            print("[OK] LinkedIn loaded")
            print()
            
            # Wait for page to fully load
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=30000)
            page.wait_for_timeout(3000)
            
            # Click on post box to open composer
            print("Opening post composer...")
            try:
                post_box = page.query_selector('[data-control-name="update-posts-share"]')
                if post_box:
                    post_box.click()
                    print("[OK] Post composer triggered")
                    page.wait_for_timeout(3000)
                else:
                    # Try alternative selector
                    post_box = page.query_selector('button[aria-label*="post"]')
                    if post_box:
                        post_box.click()
                        page.wait_for_timeout(3000)
            except Exception as e:
                print(f"[WARN] Click warning: {e}")
            
            # Find text area and type content
            print("Entering content...")
            try:
                # Multiple attempts to find text area
                text_area = None
                selectors = [
                    'div[contenteditable="true"][role="textbox"]',
                    '[data-placeholder-text*="post"]',
                    '.ql-editor[contenteditable="true"]',
                    'div[aria-label*="text"]'
                ]
                
                for selector in selectors:
                    text_area = page.query_selector(selector)
                    if text_area:
                        print(f"[OK] Found text area")
                        break
                
                if not text_area:
                    # Fallback: use keyboard to type
                    print("[INFO] Using keyboard input...")
                    page.keyboard.press('Tab')
                    page.keyboard.press('Tab')
                    page.keyboard.press('Tab')
                    page.wait_for_timeout(500)
                
                # Type the content
                page.keyboard.type(content, delay=50)
                print("[OK] Content entered")
                page.wait_for_timeout(2000)
                
                # Find and click Post button
                print("Posting...")
                try:
                    # Wait for Post button to be enabled
                    page.wait_for_timeout(3000)
                    
                    post_button_selectors = [
                        'button:has-text("Post")',
                        'button:has-text("post")',
                        '[aria-label*="Post"]'
                    ]
                    
                    for selector in post_button_selectors:
                        post_btn = page.query_selector(selector)
                        if post_btn and post_btn.is_enabled():
                            print("[OK] Found Post button")
                            post_btn.click()
                            print("[OK] Post button clicked!")
                            page.wait_for_timeout(5000)
                            break
                    
                    print()
                    print("=" * 60)
                    print("SUCCESS! Post should be published")
                    print("=" * 60)
                    print()
                    print("Check your LinkedIn profile to verify")
                    
                except Exception as e:
                    print(f"[WARN] Post button warning: {e}")
                    print("[INFO] Content entered - you may need to click Post manually")
                    page.wait_for_timeout(10000)
                    
            except Exception as e:
                print(f"[ERROR] Error entering content: {e}")
                page.wait_for_timeout(10000)
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python auto_linkedin_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
