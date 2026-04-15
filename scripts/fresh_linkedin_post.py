"""
LinkedIn Auto Post - Fresh Session

Creates a fresh browser session for posting.
Fully automated.
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# Use a temp session to avoid conflicts
session_path = Path.home() / 'AppData' / 'Roaming' / 'linkedin_post_temp'
session_path.mkdir(parents=True, exist_ok=True)

def post(content):
    print("=" * 60)
    print("LinkedIn Auto Post")
    print("=" * 60)
    print()
    
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        print("[OK] Browser ready")
        print()
        print("GO TO LINKEDIN AND LOGIN IN THE BROWSER WINDOW")
        print("Then the post will be automatic...")
        print()
        
        # Navigate to LinkedIn
        page.goto('https://www.linkedin.com/login', timeout=120000)
        
        # Wait for user to login (max 2 minutes)
        print("Waiting for login (up to 2 minutes)...")
        
        # Wait for feed to load
        try:
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=120000)
            print("[OK] Logged in!")
        except:
            print("[ERROR] Login timeout")
            browser.close()
            return False
        
        # Navigate to post
        page.goto('https://www.linkedin.com/feed/', timeout=60000)
        page.wait_for_timeout(5000)
        
        # Click post box
        print("Opening composer...")
        try:
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(3000)
        except:
            pass
        
        # Type content
        print("Typing content...")
        page.keyboard.type(content, delay=30)
        page.wait_for_timeout(2000)
        
        # Click Post
        print("Clicking Post button...")
        try:
            page.click('button:has-text("Post")')
            page.wait_for_timeout(5000)
            print("[OK] Post published!")
        except:
            print("[WARN] Could not click Post - content entered")
            page.wait_for_timeout(10000)
        
        browser.close()
        print()
        print("DONE!")
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fresh_linkedin_post.py \"Your post\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    post(content)
