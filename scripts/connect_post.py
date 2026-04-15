"""
LinkedIn Auto Poster - Connect to Existing Browser
Connects to your already-open LinkedIn tab and posts automatically.
"""

import sys
import time
import requests
from playwright.sync_api import sync_playwright

def get_debug_port():
    """Find Chrome with remote debugging enabled."""
    # Try common debug ports
    for port in [9222, 9223, 9224, 9225]:
        try:
            response = requests.get(f'http://localhost:{port}/json/version', timeout=2)
            if response.status_code == 200:
                return port
        except:
            pass
    return None

def auto_post(content):
    print("=" * 70)
    print("LINKEDIN AUTO POST - Connect to Your Browser")
    print("=" * 70)
    print()
    
    # First, try to connect to existing Chrome
    debug_port = get_debug_port()
    
    if debug_port:
        print(f"[OK] Found Chrome with debug port {debug_port}")
        print()
        
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(f'http://localhost:{debug_port}')
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else browser.new_page()
            
            # Go to LinkedIn feed
            print("Navigating to LinkedIn feed...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            page.wait_for_timeout(5000)
            
            # Check if logged in
            try:
                page.wait_for_selector('[data-control-name="nav_digest"]', timeout=10000)
                print("[OK] Already logged in!")
            except:
                print("[WARN] May need to login")
            
            page.wait_for_timeout(3000)
            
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
            
            page.wait_for_timeout(3000)
            
            # Click Post
            print("Publishing...")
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
                    page.keyboard.press('Enter')
            except Exception as e:
                print(f"[ERROR] {e}")
            
            page.wait_for_timeout(10000)
            
            print()
            print("=" * 70)
            print("Post operation complete!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Check your LinkedIn to verify the post")
            
            browser.close()
            return True
            
    else:
        print("[ERROR] No Chrome with debugging found")
        print()
        print("Please close ALL Chrome windows and run this command instead:")
        print()
        print('chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\\linkedin_session"')
        print()
        print("Then navigate to linkedin.com/login and login")
        print("Then run this script again")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python connect_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
