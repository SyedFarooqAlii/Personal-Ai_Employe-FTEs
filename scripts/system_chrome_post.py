"""
LinkedIn Auto Poster - Uses System Chrome Only
No Playwright Chromium needed.
"""

import sys
import time
from playwright.sync_api import sync_playwright

def post(content):
    print("=" * 70)
    print("LINKEDIN AUTO POST - System Chrome")
    print("=" * 70)
    print()
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    session_dir = "C:\\linkedin_post_session"
    
    print(f"Chrome: {chrome_path}")
    print(f"Session: {session_dir}")
    print()
    
    try:
        with sync_playwright() as p:
            print("Launching Chrome...")
            browser = p.chromium.launch_persistent_context(
                user_data_dir=session_dir,
                executable_path=chrome_path,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--no-sandbox'],
                timeout=120000
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn login
            print("Loading LinkedIn login...")
            page.goto('https://www.linkedin.com/login', timeout=90000)
            
            # Wait for login
            print()
            print("=" * 70)
            print("PLEASE LOGIN in the Chrome window that opened")
            print("=" * 70)
            print()
            print("You have 90 seconds...")
            print()
            
            try:
                page.wait_for_selector('[data-control-name="nav_digest"]', timeout=90000)
                print("[OK] Logged in!")
            except:
                print("[ERROR] Login timeout")
                browser.close()
                return False
            
            page.wait_for_timeout(5000)
            
            # Go to feed
            print("Going to feed...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            page.wait_for_timeout(8000)
            
            # Open composer
            print("Opening composer...")
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(5000)
            print("[OK] Composer opened")
            
            # Enter content
            print("Entering content...")
            safe = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
            
            page.evaluate(f'''
                () => {{
                    const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                    if (textbox) {{
                        textbox.innerText = "{safe}";
                        textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    }}
                }}
            ''')
            
            page.wait_for_timeout(5000)
            print("[OK] Content entered")
            
            # Click Post
            print("Publishing...")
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
            
            print("Waiting for confirmation...")
            page.wait_for_timeout(15000)
            
            # Take screenshot
            page.screenshot(path="linkedin_post_result.png")
            print("Screenshot saved: linkedin_post_result.png")
            
            print()
            print("=" * 70)
            print("Post operation complete!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Check your LinkedIn profile:")
            print("https://www.linkedin.com/in/your-profile/")
            print()
            print("Look for your recent posts!")
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python system_chrome_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    post(content)
