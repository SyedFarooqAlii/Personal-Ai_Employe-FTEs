"""
Direct LinkedIn Poster - No login check, just post
"""

import sys
from playwright.sync_api import sync_playwright

def post(content):
    print("=" * 70)
    print("LINKEDIN DIRECT POST")
    print("=" * 70)
    print()
    
    try:
        with sync_playwright() as p:
            # Connect to Chrome
            print("Connecting to Chrome...")
            browser = p.chromium.connect_over_cdp('http://localhost:9222')
            print("[OK] Connected")
            
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else browser.new_page()
            
            # Go directly to feed
            print("Loading LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=90000)
            page.wait_for_timeout(8000)
            
            # Click post box
            print("Opening composer...")
            try:
                page.click('[data-control-name="update-posts-share"]')
                page.wait_for_timeout(5000)
            except:
                print("Using keyboard...")
                page.keyboard.press('Tab')
                page.keyboard.press('Tab')
                page.keyboard.press('Enter')
                page.wait_for_timeout(3000)
            
            # Enter content
            print("Entering content...")
            safe = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ').replace("'", "\\'")
            page.evaluate(f'() => {{ const t = document.querySelector("div[contenteditable=true][role=textbox]"); if(t) {{ t.innerText = "{safe}"; t.dispatchEvent(new Event("input", {{bubbles:true}})); }} }}')
            page.wait_for_timeout(3000)
            
            # Click Post
            print("Posting...")
            page.evaluate('() => { const btns = document.querySelectorAll("button"); for(let b of btns) { if(b.textContent.includes("Post")) { b.click(); return true; } } return false; }')
            page.wait_for_timeout(10000)
            
            print()
            print("[OK] Post operation complete!")
            print()
            print(f"Content: {content[:80]}...")
            print()
            print("Check LinkedIn to verify!")
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python direct_post.py \"Your post\"")
        sys.exit(1)
    post(" ".join(sys.argv[1:]))
