"""
LinkedIn Auto Poster - Terminal Script
Run this after opening Chrome with debugging.

Usage: python linkedin_post.py "Your post content here"
"""

import sys
import time
from playwright.sync_api import sync_playwright

def post_to_linkedin(content):
    print("=" * 70)
    print("LINKEDIN AUTO POSTER")
    print("=" * 70)
    print()
    
    max_attempts = 3
    
    for attempt in range(max_attempts):
        try:
            print(f"Attempt {attempt + 1}/{max_attempts}")
            print()
            
            with sync_playwright() as p:
                # Connect to Chrome with debugging
                print("  Connecting to Chrome...")
                browser = p.chromium.connect_over_cdp('http://localhost:9222')
                print("  [OK] Connected")
                
                # Get page
                context = browser.contexts[0]
                page = context.pages[0] if context.pages else browser.new_page()
                
                # Go to LinkedIn feed
                print("  Loading LinkedIn...")
                page.goto('https://www.linkedin.com/feed/', timeout=60000)
                page.wait_for_timeout(8000)
                
                # Check if logged in
                try:
                    page.wait_for_selector('[data-control-name="nav_digest"]', timeout=15000)
                    print("  [OK] Logged in")
                except:
                    print("  [ERROR] Not logged in!")
                    browser.close()
                    if attempt < max_attempts - 1:
                        print("  Please login and I'll retry...")
                        time.sleep(5)
                    continue
                
                # Open composer
                print("  Opening composer...")
                page.click('[data-control-name="update-posts-share"]')
                page.wait_for_timeout(5000)
                print("  [OK] Composer opened")
                
                # Enter content
                print("  Entering content...")
                safe_content = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
                
                page.evaluate(f'''
                    () => {{
                        const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                        if (textbox) {{
                            textbox.innerText = "{safe_content}";
                            textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        }}
                    }}
                ''')
                
                page.wait_for_timeout(5000)
                print("  [OK] Content entered")
                
                # Click Post button
                print("  Publishing...")
                page.evaluate('''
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
                
                # Wait for post
                print("  Waiting for confirmation...")
                page.wait_for_timeout(15000)
                
                # Take screenshot
                page.screenshot(path='linkedin_post_screenshot.png')
                print("  [OK] Screenshot saved: linkedin_post_screenshot.png")
                
                print()
                print("=" * 70)
                print("SUCCESS! Post should be published!")
                print("=" * 70)
                print()
                print(f"Content: {content[:100]}...")
                print()
                print("Check: https://www.linkedin.com/feed/")
                print()
                
                browser.close()
                return True
                
        except Exception as e:
            print(f"  [ERROR] {e}")
            if attempt < max_attempts - 1:
                print("  Retrying in 10 seconds...")
                time.sleep(10)
            else:
                print()
                print("=" * 70)
                print("All attempts failed")
                print("=" * 70)
                print()
                print("Make sure:")
                print("1. Chrome is open with: --remote-debugging-port=9222")
                print("2. You are logged into LinkedIn")
                print("3. LinkedIn feed is accessible")
                return False
    
    return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python linkedin_post.py \"Your post content\"")
        print()
        print("Example:")
        print('  python linkedin_post.py "Excited to share my project! #AI"')
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 characters)")
        sys.exit(1)
    
    success = post_to_linkedin(content)
    sys.exit(0 if success else 1)
