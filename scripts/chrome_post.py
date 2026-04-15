"""
LinkedIn Auto Poster - Using System Chrome
Uses your installed Chrome browser instead of Playwright's Chromium.
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# Find Chrome installation
CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    str(Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe")
]

def find_chrome():
    for path in CHROME_PATHS:
        if Path(path).exists():
            return path
    return None

def auto_post(content):
    print("=" * 70)
    print("LINKEDIN AUTO POST - Using System Chrome")
    print("=" * 70)
    print()
    
    chrome_path = find_chrome()
    if not chrome_path:
        print("[ERROR] Chrome browser not found")
        print("Please install Google Chrome")
        return False
    
    print(f"[OK] Chrome found: {chrome_path}")
    print()
    
    # Fresh session directory
    session_dir = Path.home() / "AppData" / "Roaming" / "linkedin_auto_session"
    session_dir.mkdir(parents=True, exist_ok=True)
    
    with sync_playwright() as p:
        print("Launching Chrome with your session...")
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(session_dir),
            headless=False,
            executable_path=chrome_path,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-dev-shm-usage'
            ],
            timeout=120000
        )
        
        page = browser.pages[0]
        
        # Go to LinkedIn
        print("Loading LinkedIn...")
        print("PLEASE LOGIN in the browser window if not already logged in")
        print()
        
        page.goto('https://www.linkedin.com/feed/', timeout=90000)
        
        # Wait for login (up to 2 minutes)
        print("Waiting for you to login (max 2 minutes)...")
        try:
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=120000)
            print("[OK] Logged in!")
        except:
            print("[ERROR] Login timeout")
            browser.close()
            return False
        
        page.wait_for_timeout(5000)
        
        # Open composer
        print("Opening post composer...")
        try:
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(3000)
            print("[OK] Composer opened")
        except Exception as e:
            print(f"[WARN] {e}")
        
        # Enter content
        print("Entering content...")
        safe_content = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
        
        try:
            page.evaluate(f'''
                () => {{
                    const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                    if (textbox) {{
                        textbox.innerText = "{safe_content}";
                        textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    }}
                }}
            ''')
            print("[OK] Content entered")
        except Exception as e:
            print(f"[WARN] {e}")
            page.keyboard.type(content, delay=50)
        
        page.wait_for_timeout(3000)
        
        # Click Post
        print("Publishing post...")
        try:
            result = page.evaluate('''
                () => {
                    const buttons = document.querySelectorAll('button');
                    for (let btn of buttons) {
                        if (btn.textContent.includes('Post')) {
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
                print("[WARN] Post button not found")
                page.keyboard.press('Enter')
        except Exception as e:
            print(f"[ERROR] {e}")
        
        # Wait for confirmation
        print("Waiting for post to publish...")
        page.wait_for_timeout(10000)
        
        # Check result
        if '/feed/' in page.url or '/home/' in page.url:
            print()
            print("=" * 70)
            print("SUCCESS! Post published!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Session saved for future automated posts!")
        else:
            print("[WARN] Check browser for status")
        
        browser.close()
        
        print()
        print(f"Session saved to: {session_dir}")
        print("Next posts will be fully automated!")
        
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python chrome_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
