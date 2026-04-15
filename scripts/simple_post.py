"""
Simple LinkedIn Auto Poster
More robust version with retries.
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

SESSION = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'

def post(content, retries=3):
    print("=" * 70)
    print("LinkedIn Auto Poster")
    print("=" * 70)
    print()
    
    for attempt in range(retries):
        try:
            print(f"Attempt {attempt + 1}/{retries}")
            print()
            
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(SESSION),
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled', '--no-sandbox'],
                    timeout=120000
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                print("Loading LinkedIn...")
                page.goto('https://www.linkedin.com/feed/', timeout=90000)
                page.wait_for_timeout(8000)
                
                print("Opening composer...")
                try:
                    page.click('[data-control-name="update-posts-share"]')
                    page.wait_for_timeout(4000)
                except:
                    pass
                
                print("Entering content...")
                page.keyboard.type(content, delay=40)
                page.wait_for_timeout(3000)
                
                print("Posting...")
                try:
                    page.click('button:has-text("Post")')
                except:
                    page.evaluate('() => document.querySelector("button").click()')
                
                page.wait_for_timeout(10000)
                
                browser.close()
                
                print()
                print("[OK] Post completed!")
                print()
                print(f"Content: {content[:80]}...")
                print()
                print("Check LinkedIn to verify")
                return True
                
        except Exception as e:
            print(f"[ERROR] Attempt {attempt + 1}: {e}")
            if attempt < retries - 1:
                print("Retrying in 10 seconds...")
                time.sleep(10)
            else:
                print()
                print("All attempts failed")
                return False
    
    return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python simple_post.py \"Your post\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    post(content)
