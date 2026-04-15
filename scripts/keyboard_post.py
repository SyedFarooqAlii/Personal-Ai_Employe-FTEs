"""
LinkedIn Keyboard-Based Auto Post
Uses keyboard instead of click selectors - more reliable!
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def post(content):
    print("=" * 70)
    print("LINKEDIN KEYBOARD AUTO POST")
    print("=" * 70)
    print()
    print("Opening Chrome... WATCH THE WINDOW!")
    print()
    
    session_dir = Path.home() / "AppData" / "Roaming" / "linkedin_auto_session"
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(session_dir),
            executable_path=chrome_path,
            headless=False,
            args=['--disable-blink-features=AutomationControlled', '--no-sandbox'],
            timeout=120000
        )
        
        page = browser.pages[0]
        
        # Go to feed
        print("Loading LinkedIn...")
        page.goto('https://www.linkedin.com/feed/', timeout=90000)
        page.wait_for_timeout(8000)
        
        # Use keyboard to open composer (Tab Tab Enter)
        print("Opening composer with keyboard...")
        page.keyboard.press('Tab')
        page.wait_for_timeout(500)
        page.keyboard.press('Tab')
        page.wait_for_timeout(500)
        page.keyboard.press('Enter')
        page.wait_for_timeout(3000)
        print("[OK] Composer should be open")
        
        # Type content
        print("Typing content...")
        page.keyboard.type(content, delay=50)
        page.wait_for_timeout(3000)
        print("[OK] Content typed")
        
        # Submit with Enter
        print("Submitting post...")
        page.keyboard.press('Enter')
        page.wait_for_timeout(500)
        page.keyboard.press('Enter')
        page.wait_for_timeout(12000)
        
        # Screenshot
        page.screenshot(path='keyboard_post_proof.png')
        
        print()
        print("=" * 70)
        print("Post operation complete!")
        print("=" * 70)
        print()
        print(f"Content: {content[:80]}...")
        print()
        print("Screenshot: keyboard_post_proof.png")
        print("Check LinkedIn to verify!")
        
        browser.close()
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python keyboard_post.py \"Your post\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    post(content)
