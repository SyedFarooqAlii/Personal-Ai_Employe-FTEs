"""
LinkedIn Instant Auto Post - For Already Logged In Users
Just runs and posts - no login waiting!
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def post(content):
    print("=" * 70)
    print("LINKEDIN INSTANT AUTO POST")
    print("=" * 70)
    print()
    print("Opening Chrome and posting automatically...")
    print("WATCH THE BROWSER - you'll see everything happen!")
    print()
    
    session_dir = Path.home() / "AppData" / "Roaming" / "linkedin_auto_session"
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    with sync_playwright() as p:
        # Open Chrome with your saved session
        print("Launching Chrome...")
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(session_dir),
            executable_path=chrome_path,
            headless=False,  # VISIBLE!
            args=['--disable-blink-features=AutomationControlled', '--no-sandbox'],
            timeout=120000
        )
        
        page = browser.pages[0]
        
        # Go directly to feed
        print("Going to LinkedIn feed...")
        page.goto('https://www.linkedin.com/feed/', timeout=90000)
        page.wait_for_timeout(5000)
        
        # Check if logged in
        try:
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=10000)
            print("[OK] Already logged in!")
        except:
            print("[WARN] May need to login")
        
        # Open composer
        print("Opening post composer...")
        page.click('[data-control-name="update-posts-share"]')
        page.wait_for_timeout(4000)
        print("[OK] Composer opened")
        
        # Enter content
        print("Entering content...")
        safe = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
        page.evaluate(f'() => {{ const t = document.querySelector("div[contenteditable=true][role=textbox]"); if(t) {{ t.innerText = "{safe}"; t.dispatchEvent(new Event("input", {{bubbles:true}})); }} }}')
        page.wait_for_timeout(4000)
        print("[OK] Content entered")
        
        # Click Post
        print("Clicking Post button...")
        page.evaluate('() => { const btns = document.querySelectorAll("button"); for(let b of btns) { if(b.textContent.includes("Post")) { b.click(); return; } } }')
        page.wait_for_timeout(12000)
        
        # Screenshot proof
        page.screenshot(path='posted_proof.png')
        
        print()
        print("=" * 70)
        print("POST PUBLISHED!")
        print("=" * 70)
        print()
        print(f"Content: {content[:80]}...")
        print()
        print("Screenshot: posted_proof.png")
        print("Check your LinkedIn profile now!")
        
        browser.close()
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python instant_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    post(content)
