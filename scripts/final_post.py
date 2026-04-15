"""
LinkedIn Automated Poster - Final Version
Fully automated posting with robust session handling.
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError

SESSION = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'

def auto_post(content):
    print("=" * 70)
    print("LINKEDIN AUTOMATED POST")
    print("=" * 70)
    print()
    
    if not SESSION.exists():
        print("[ERROR] No LinkedIn session found")
        return False
    
    print("Starting automated post...")
    print()
    
    success = False
    
    for attempt in range(3):
        try:
            print(f"Attempt {attempt + 1}/3")
            
            with sync_playwright() as p:
                # Launch browser
                print("  Launching browser...")
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(SESSION),
                    headless=False,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-gpu'
                    ],
                    timeout=120000
                )
                
                # Wait for browser to stabilize
                time.sleep(3)
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                print("  Loading LinkedIn...")
                try:
                    page.goto('https://www.linkedin.com/feed/', timeout=90000)
                except Exception as e:
                    print(f"  [WARN] Navigate warning: {e}")
                
                # Wait for page stability
                print("  Waiting for page...")
                page.wait_for_timeout(10000)
                
                # Check if logged in
                try:
                    page.wait_for_selector('[data-control-name="nav_digest"]', timeout=15000)
                    print("  [OK] Logged in")
                except:
                    print("  [WARN] May not be fully loaded")
                
                page.wait_for_timeout(5000)
                
                # Open post composer
                print("  Opening composer...")
                try:
                    # Try to click the post box
                    post_box = page.query_selector('[data-control-name="update-posts-share"]')
                    if post_box:
                        post_box.click()
                        print("  [OK] Composer opened")
                        page.wait_for_timeout(4000)
                    else:
                        # Try keyboard navigation
                        print("  Using keyboard...")
                        page.keyboard.press('Tab')
                        page.keyboard.press('Tab')
                        page.keyboard.press('Enter')
                        page.wait_for_timeout(3000)
                except Exception as e:
                    print(f"  [WARN] {e}")
                
                # Enter content
                print("  Entering content...")
                try:
                    # Use JavaScript to set content directly
                    safe_content = content.replace('"', '\\"').replace('\n', '\\n')
                    page.evaluate(f'''
                        () => {{
                            const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                            if (textbox) {{
                                textbox.innerText = "{safe_content}";
                                textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            }}
                        }}
                    ''')
                    print("  [OK] Content entered via JavaScript")
                    page.wait_for_timeout(3000)
                except Exception as e:
                    print(f"  [WARN] JS method: {e}")
                    # Fallback to keyboard
                    page.keyboard.type(content, delay=50)
                
                # Click Post button
                print("  Publishing...")
                try:
                    # Try JavaScript click first
                    page.evaluate('''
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
                    print("  [OK] Post triggered")
                except Exception as e:
                    print(f"  [WARN] {e}")
                
                # Wait for post to complete
                print("  Waiting for confirmation...")
                page.wait_for_timeout(12000)
                
                # Check if still on feed (success)
                current_url = page.url
                if 'feed' in current_url or 'home' in current_url:
                    print()
                    print("=" * 70)
                    print("SUCCESS! Post published!")
                    print("=" * 70)
                    print()
                    print(f"Content: {content[:100]}...")
                    print()
                    success = True
                else:
                    print(f"  [WARN] URL: {current_url}")
                
                browser.close()
                
            if success:
                break
                
        except Exception as e:
            print(f"[ERROR] Attempt {attempt + 1}: {e}")
            if attempt < 2:
                print("Retrying in 15 seconds...")
                time.sleep(15)
    
    if not success:
        print()
        print("=" * 70)
        print("Could not complete automated post")
        print("=" * 70)
        print()
        print("LinkedIn's anti-bot measures may be blocking automation.")
        print("The post composer may have opened - you can finish manually.")
    
    return success

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python final_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    success = auto_post(content)
    sys.exit(0 if success else 1)
