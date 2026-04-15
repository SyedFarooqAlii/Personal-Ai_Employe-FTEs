"""
LinkedIn Auto Poster - Posts to already-open Chrome browser
Run this AFTER running start_chrome.bat and logging into LinkedIn.
"""

import sys
import time
from playwright.sync_api import sync_playwright

def auto_post(content):
    print("=" * 70)
    print("LINKEDIN AUTO POST")
    print("=" * 70)
    print()
    
    try:
        with sync_playwright() as p:
            # Connect to Chrome with debugging port
            print("Connecting to Chrome...")
            browser = p.chromium.connect_over_cdp('http://localhost:9222')
            print("[OK] Connected!")
            
            # Get the first page/context
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else browser.new_page()
            
            # Navigate to LinkedIn feed
            print("Going to LinkedIn feed...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            page.wait_for_timeout(5000)
            
            # Check if logged in
            print("Checking login status...")
            try:
                page.wait_for_selector('[data-control-name="nav_digest"]', timeout=15000)
                print("[OK] Logged in!")
            except:
                print("[ERROR] Not logged in!")
                print("Please login in the Chrome window, then run this script again")
                browser.close()
                return False
            
            # Open post composer
            print("Opening post composer...")
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(4000)
            print("[OK] Composer opened")
            
            # Enter content using JavaScript (most reliable)
            print("Entering content...")
            safe_content = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ').replace("'", "\\'")
            
            page.evaluate(f'''
                () => {{
                    const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                    if (textbox) {{
                        textbox.innerText = "{safe_content}";
                        textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        textbox.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    }}
                }}
            ''')
            
            page.wait_for_timeout(3000)
            print("[OK] Content entered")
            
            # Click Post button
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
                    // Try alternative
                    const postBtn = document.querySelector('[aria-label*="Post"]');
                    if (postBtn) {
                        postBtn.click();
                        return true;
                    }
                    return false;
                }
            ''')
            
            if result:
                print("[OK] Post button clicked!")
            else:
                print("[WARN] Trying keyboard fallback...")
                page.keyboard.press('Enter')
            
            # Wait for post to complete
            print("Waiting for confirmation...")
            page.wait_for_timeout(12000)
            
            print()
            print("=" * 70)
            print("SUCCESS! Post should be published!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Check your LinkedIn profile to verify!")
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"[ERROR] {e}")
        print()
        print("Make sure you ran start_chrome.bat first and logged into LinkedIn")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python do_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
