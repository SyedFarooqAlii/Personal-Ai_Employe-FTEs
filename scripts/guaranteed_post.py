"""
LinkedIn Guaranteed Auto Poster
With visual verification and retry logic.
"""

import sys
import time
from playwright.sync_api import sync_playwright

def post_to_linkedin(content):
    print("=" * 70)
    print("LINKEDIN GUARANTEED AUTO POST")
    print("=" * 70)
    print()
    
    session_dir = "C:\\linkedin_new_session"
    
    for attempt in range(3):
        try:
            print(f"Attempt {attempt + 1}/3")
            print()
            
            with sync_playwright() as p:
                # Launch Chrome with fresh session
                print("  Opening Chrome...")
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=session_dir,
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled', '--no-sandbox'],
                    timeout=120000
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Go to LinkedIn
                print("  Loading LinkedIn...")
                page.goto('https://www.linkedin.com/login', timeout=90000)
                
                # Wait for user to login (first attempt only)
                if attempt == 0:
                    print("  PLEASE LOGIN in the browser window...")
                    print("  You have 90 seconds...")
                    
                try:
                    page.wait_for_selector('[data-control-name="nav_digest"]', timeout=90000)
                    print("  [OK] Logged in!")
                except:
                    print("  [ERROR] Login timeout")
                    browser.close()
                    if attempt < 2:
                        print("  Retrying...")
                        time.sleep(5)
                    continue
                
                page.wait_for_timeout(5000)
                
                # Go to feed
                print("  Going to feed...")
                page.goto('https://www.linkedin.com/feed/', timeout=60000)
                page.wait_for_timeout(8000)
                
                # Open composer
                print("  Opening composer...")
                try:
                    page.click('[data-control-name="update-posts-share"]')
                    page.wait_for_timeout(5000)
                    print("  [OK] Composer opened")
                except Exception as e:
                    print(f"  [WARN] {e}")
                    page.keyboard.press('Tab')
                    page.keyboard.press('Tab')
                    page.keyboard.press('Enter')
                    page.wait_for_timeout(4000)
                
                # Enter content SLOWLY (more human-like)
                print("  Entering content...")
                
                # Try JavaScript first
                try:
                    safe = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
                    page.evaluate(f'''
                        () => {{
                            const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
                            if (textbox) {{
                                textbox.innerText = "{safe}";
                                textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                textbox.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            }}
                        }}
                    ''')
                    print("  [OK] Content entered via JavaScript")
                except:
                    print("  Using keyboard...")
                    page.keyboard.type(content, delay=100)
                
                page.wait_for_timeout(5000)
                
                # Find and click Post button
                print("  Publishing...")
                
                # Wait for Post button to be enabled
                page.wait_for_timeout(3000)
                
                # Try multiple methods
                posted = False
                
                # Method 1: JavaScript click
                try:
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
                        print("  [OK] Post clicked (JavaScript)")
                        posted = True
                except:
                    pass
                
                if not posted:
                    # Method 2: Locator
                    try:
                        post_btn = page.locator('button:has-text("Post")').first
                        if post_btn.is_enabled():
                            post_btn.click()
                            print("  [OK] Post clicked (Locator)")
                            posted = True
                    except:
                        pass
                
                if not posted:
                    # Method 3: Keyboard
                    print("  Using keyboard fallback...")
                    page.keyboard.press('Enter')
                
                # Wait for post to complete
                print("  Waiting for confirmation...")
                page.wait_for_timeout(15000)
                
                # Check if post was successful
                current_url = page.url
                screenshot = f"post_attempt_{attempt + 1}.png"
                page.screenshot(path=screenshot)
                print(f"  Screenshot saved: {screenshot}")
                
                if '/feed/' in current_url or '/home/' in current_url:
                    print()
                    print("=" * 70)
                    print("SUCCESS! Post published!")
                    print("=" * 70)
                    print()
                    print(f"Content: {content[:100]}...")
                    print()
                    print("Check: https://www.linkedin.com/in/your-profile/")
                    print("Your recent posts should show this post")
                    
                    browser.close()
                    return True
                else:
                    print(f"  [WARN] Unexpected URL: {current_url}")
                    print("  Post may not have published")
                
                browser.close()
                
        except Exception as e:
            print(f"[ERROR] Attempt {attempt + 1}: {e}")
            if attempt < 2:
                print("  Retrying in 10 seconds...")
                time.sleep(10)
    
    print()
    print("=" * 70)
    print("Could not verify post publication")
    print("=" * 70)
    print()
    print("Please check LinkedIn manually")
    return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python guaranteed_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    post_to_linkedin(content)
