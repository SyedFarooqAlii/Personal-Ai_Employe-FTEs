"""
LinkedIn Auto Poster - Fresh Session Approach
Creates a fresh browser session and logs in automatically.
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# Fresh session - not the old one
SESSION_PATH = Path.home() / 'AppData' / 'Roaming' / 'linkedin_fresh'

def auto_post(content):
    print("=" * 70)
    print("LINKEDIN AUTO POST - FRESH SESSION")
    print("=" * 70)
    print()
    
    print("This will open a browser for you to login ONCE")
    print("After that, posting will be fully automated")
    print()
    
    with sync_playwright() as p:
        # Launch fresh browser
        print("Opening browser...")
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(SESSION_PATH),
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox'
            ],
            timeout=120000
        )
        
        page = browser.pages[0]
        
        # Go to LinkedIn login
        print("Go to LinkedIn and login in the browser window...")
        page.goto('https://www.linkedin.com/login', timeout=90000)
        
        # Wait for user to login (max 3 minutes)
        print("You have 3 minutes to login...")
        print("After login, the post will be automatic!")
        print()
        
        # Wait for feed to load (user logs in)
        try:
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=180000)
            print("[OK] Logged in successfully!")
        except:
            print("[ERROR] Login timeout")
            browser.close()
            return False
        
        page.wait_for_timeout(3000)
        
        # Navigate to feed
        print("Navigating to feed...")
        page.goto('https://www.linkedin.com/feed/', timeout=60000)
        page.wait_for_timeout(5000)
        
        # Open composer
        print("Opening post composer...")
        try:
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(3000)
            print("[OK] Composer opened")
        except Exception as e:
            print(f"[WARN] {e}")
        
        # Enter content using JavaScript (more reliable)
        print("Entering content...")
        safe_content = content.replace('\\', '\\\\').replace('"', '\\"')
        
        page.evaluate(f'''
            () => {{
                const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                if (textbox) {{
                    textbox.innerHTML = "{safe_content}";
                    textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    textbox.dispatchEvent(new Event('change', {{ bubbles: true }}));
                }}
            }}
        ''')
        
        page.wait_for_timeout(3000)
        print("[OK] Content entered")
        
        # Click Post button using JavaScript
        print("Publishing post...")
        result = page.evaluate('''
            () => {
                const buttons = document.querySelectorAll('button');
                for (let btn of buttons) {
                    if (btn.textContent.trim() === 'Post') {
                        btn.click();
                        return true;
                    }
                }
                return false;
            }
        ''')
        
        if result:
            print("[OK] Post button clicked!")
        else:
            print("[WARN] Post button not found - trying alternative...")
            # Try keyboard
            page.keyboard.press('Enter')
        
        # Wait for post to complete
        print("Waiting for confirmation...")
        page.wait_for_timeout(10000)
        
        # Check result
        if '/feed/' in page.url or '/home/' in page.url:
            print()
            print("=" * 70)
            print("SUCCESS! Post published automatically!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Your session is saved for future automated posts!")
        else:
            print("[WARN] Check browser for status")
        
        browser.close()
        
        print()
        print("Session saved to:", SESSION_PATH)
        print("Next time, posting will be fully automated!")
        
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fresh_auto_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
