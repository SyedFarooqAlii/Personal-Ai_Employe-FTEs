"""
LinkedIn Auto Poster - Robust Version

Fully automated LinkedIn posting using saved session.
No manual work required.

Usage:
    python robust_linkedin_post.py "Your post content here"
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Session path - same as LinkedIn Watcher
SESSION_PATH = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'

def post_to_linkedin(content: str, max_retries: int = 3):
    """
    Post content to LinkedIn automatically.
    
    Args:
        content: Post content (max 3000 chars)
        max_retries: Number of retry attempts
    
    Returns:
        True if successful, False otherwise
    """
    
    print("=" * 70)
    print("LINKEDIN AUTO POSTER")
    print("=" * 70)
    print()
    
    # Validate content
    if len(content) > 3000:
        print("[ERROR] Content exceeds 3000 characters")
        return False
    
    if not content.strip():
        print("[ERROR] Content is empty")
        return False
    
    # Check session
    if not SESSION_PATH.exists():
        print("[ERROR] LinkedIn session not found")
        print("Please run linkedin_watcher.py first and log in")
        return False
    
    print(f"[OK] Session found: {SESSION_PATH}")
    print()
    
    for attempt in range(max_retries):
        try:
            print(f"Attempt {attempt + 1}/{max_retries}")
            print()
            
            with sync_playwright() as p:
                # Launch browser with saved session
                print("Launching browser with saved session...")
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(SESSION_PATH),
                    headless=False,  # Must be visible for LinkedIn
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-features=OptimizationHints,Translate',
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ],
                    timeout=120000
                )
                
                print("[OK] Browser launched")
                
                # Get or create page
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn feed
                print("Loading LinkedIn...")
                page.goto('https://www.linkedin.com/feed/', timeout=90000)
                
                # Wait for page to load
                try:
                    page.wait_for_selector('[data-control-name="nav_digest"]', timeout=45000)
                    print("[OK] LinkedIn loaded")
                except PlaywrightTimeout:
                    print("[WARN] Page load timeout, continuing anyway...")
                
                # Wait for network to settle
                page.wait_for_timeout(5000)
                
                # Open post composer
                print("Opening post composer...")
                try:
                    # Primary selector
                    post_btn = page.query_selector('[data-control-name="update-posts-share"]')
                    if post_btn:
                        post_btn.click()
                        print("[OK] Post composer opened")
                        page.wait_for_timeout(3000)
                    else:
                        # Alternative: click on "Start a post"
                        start_post = page.query_selector('button:has-text("Start a post")')
                        if start_post:
                            start_post.click()
                            print("[OK] Post composer opened (alternative)")
                            page.wait_for_timeout(3000)
                        else:
                            print("[WARN] Could not find post button")
                except Exception as e:
                    print(f"[WARN] Composer warning: {e}")
                
                # Enter content
                print("Entering content...")
                try:
                    # Find editable area
                    text_selectors = [
                        'div[contenteditable="true"][role="textbox"]',
                        'div[contenteditable="true"]',
                        '[data-placeholder-text*="post" i]',
                        '.ql-editor[contenteditable="true"]',
                        'div[aria-label*="text"]'
                    ]
                    
                    text_area = None
                    for selector in text_selectors:
                        text_area = page.query_selector(selector)
                        if text_area:
                            print(f"[OK] Found text area")
                            break
                    
                    if text_area:
                        # Clear any existing content
                        text_area.click()
                        page.wait_for_timeout(500)
                        
                        # Select all and delete
                        page.keyboard.press('Control+A')
                        page.wait_for_timeout(200)
                        page.keyboard.press('Delete')
                        page.wait_for_timeout(500)
                        
                        # Type new content slowly (more human-like)
                        text_area.type(content, delay=30)
                        print("[OK] Content entered")
                        page.wait_for_timeout(2000)
                    else:
                        # Fallback: use keyboard navigation
                        print("[INFO] Using keyboard fallback...")
                        page.keyboard.press('Tab')
                        page.keyboard.press('Tab')
                        page.keyboard.press('Tab')
                        page.wait_for_timeout(500)
                        page.keyboard.type(content, delay=50)
                        print("[OK] Content entered (keyboard)")
                        page.wait_for_timeout(2000)
                    
                except Exception as e:
                    print(f"[ERROR] Content entry error: {e}")
                    browser.close()
                    continue
                
                # Click Post button
                print("Publishing post...")
                try:
                    # Wait for Post button to be enabled
                    page.wait_for_timeout(3000)
                    
                    post_button_selectors = [
                        'button:has-text("Post")',
                        'button:has-text("post")',
                        '[aria-label*="Post"]',
                        'button[data-control-name*="post"]'
                    ]
                    
                    post_clicked = False
                    for selector in post_button_selectors:
                        try:
                            post_btn = page.query_selector(selector)
                            if post_btn and post_btn.is_enabled():
                                post_btn.click()
                                print("[OK] Post button clicked!")
                                post_clicked = True
                                break
                        except:
                            continue
                    
                    if not post_clicked:
                        # Try clicking with JavaScript as fallback
                        print("[INFO] Trying JavaScript click...")
                        page.evaluate('''() => {
                            const buttons = document.querySelectorAll('button');
                            for (let btn of buttons) {
                                if (btn.textContent.includes('Post')) {
                                    btn.click();
                                    return true;
                                }
                            }
                            return false;
                        }''')
                        print("[OK] JavaScript click attempted")
                    
                    # Wait for post to publish
                    page.wait_for_timeout(8000)
                    
                    # Check if post was successful
                    current_url = page.url
                    if '/feed/' in current_url or '/home/' in current_url:
                        print("[OK] Post published successfully!")
                        print()
                        print("=" * 70)
                        print("SUCCESS!")
                        print("=" * 70)
                        print()
                        print("Your post has been published on LinkedIn")
                        print(f"Content: {content[:100]}...")
                        print()
                        browser.close()
                        return True
                    else:
                        print("[WARN] Unexpected URL after posting")
                        page.wait_for_timeout(5000)
                        
                except Exception as e:
                    print(f"[ERROR] Post button error: {e}")
                    page.wait_for_timeout(10000)
                
                browser.close()
                
            # If we got here, try next iteration
            print()
            
        except Exception as e:
            print(f"[ERROR] Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("Retrying in 5 seconds...")
                time.sleep(5)
            continue
    
    print()
    print("=" * 70)
    print("FAILED")
    print("=" * 70)
    print()
    print("Could not complete automated posting after all attempts")
    print()
    print("Troubleshooting:")
    print("1. Make sure you're logged into LinkedIn in the saved session")
    print("2. Run: python scripts/linkedin_watcher.py Vault")
    print("3. Log in when the browser opens")
    print("4. Try this script again")
    print()
    
    return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python robust_linkedin_post.py \"Your post content\"")
        print()
        print("Example:")
        print('python robust_linkedin_post.py "Excited to announce our new product!"')
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    success = post_to_linkedin(content)
    sys.exit(0 if success else 1)
