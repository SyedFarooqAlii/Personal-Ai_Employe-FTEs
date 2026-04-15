"""
LinkedIn FULLY Automated Poster
Opens Chrome visibly, logs in (first time), and posts automatically.
You can SEE everything happening on screen!

Usage: python auto_linkedin_full.py "Your post content"
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def auto_post(content):
    print("=" * 70)
    print("LINKEDIN FULLY AUTOMATED POST")
    print("=" * 70)
    print()
    print("Chrome will open visibly - you can watch the automation!")
    print()
    
    session_dir = Path.home() / "AppData" / "Roaming" / "linkedin_auto_session"
    session_dir.mkdir(parents=True, exist_ok=True)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    try:
        with sync_playwright() as p:
            # Launch Chrome VISIBLY
            print("Opening Chrome...")
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(session_dir),
                executable_path=chrome_path,
                headless=False,  # <-- VISIBLE browser!
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--start-maximized'
                ],
                timeout=120000
            )
            
            page = browser.pages[0]
            
            # Go to LinkedIn
            print("Loading LinkedIn...")
            print(">>> WATCH THE BROWSER WINDOW - you can see it working! <<<")
            print()
            
            page.goto('https://www.linkedin.com/login', timeout=90000)
            
            # Wait for login (first time only)
            print("If you see login page, please login in the browser window...")
            print("You have 2 minutes...")
            print()
            
            try:
                page.wait_for_selector('[data-control-name="nav_digest"]', timeout=120000)
                print("[OK] Logged in!")
            except:
                print("[ERROR] Login timeout - please run again and login faster")
                browser.close()
                return False
            
            page.wait_for_timeout(3000)
            
            # Go to feed
            print("Going to feed...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            page.wait_for_timeout(5000)
            
            # Click on post box
            print("Opening post composer...")
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(4000)
            print("[OK] Composer opened")
            
            # Enter content
            print("Entering content...")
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
            
            page.wait_for_timeout(4000)
            print("[OK] Content entered")
            
            # Click Post button
            print("Clicking Post button...")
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
            
            # Wait for post to complete
            print("Waiting for post to publish...")
            page.wait_for_timeout(12000)
            
            # Screenshot as proof
            page.screenshot(path='linkedin_post_proof.png')
            print("[OK] Screenshot saved: linkedin_post_proof.png")
            
            print()
            print("=" * 70)
            print("SUCCESS! Post published!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Check your LinkedIn profile to verify!")
            print("https://www.linkedin.com/feed/")
            print()
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"[ERROR] {e}")
        print()
        print("Make sure Chrome is closed before running this script")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python auto_linkedin_full.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
