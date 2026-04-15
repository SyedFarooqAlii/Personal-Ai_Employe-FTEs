"""
LinkedIn Auto Post - STEP 2
Run this AFTER running step1_open.bat and seeing LinkedIn feed.
"""

import sys
from playwright.sync_api import sync_playwright

def post(content):
    print("=" * 70)
    print("LINKEDIN AUTO POST - STEP 2")
    print("=" * 70)
    print()
    
    try:
        with sync_playwright() as p:
            # Connect to Chrome opened by step1
            print("Connecting to Chrome...")
            browser = p.chromium.connect_over_cdp('http://localhost:9222')
            print("[OK] Connected!")
            
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else browser.new_page()
            
            # Go to feed
            print("Loading LinkedIn feed...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            page.wait_for_timeout(5000)
            
            # Open composer
            print("Opening composer...")
            page.click('[data-control-name="update-posts-share"]')
            page.wait_for_timeout(4000)
            
            # Enter content
            print("Entering content...")
            safe = content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
            page.evaluate(f'() => {{ const t = document.querySelector("div[contenteditable=true][role=textbox]"); if(t) {{ t.innerText = "{safe}"; t.dispatchEvent(new Event("input", {{bubbles:true}})); }} }}')
            page.wait_for_timeout(3000)
            
            # Click Post
            print("Publishing...")
            page.evaluate('() => { const btns = document.querySelectorAll("button"); for(let b of btns) { if(b.textContent.includes("Post")) { b.click(); return; } } }')
            page.wait_for_timeout(10000)
            
            print()
            print("=" * 70)
            print("SUCCESS! Post should be published!")
            print("=" * 70)
            print()
            print(f"Content: {content[:100]}...")
            print()
            print("Check your LinkedIn profile to verify!")
            
            browser.close()
            return True
            
    except Exception as e:
        print(f"[ERROR] {e}")
        print()
        print("Make sure you ran step1_open.bat first and LinkedIn is open")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python step2_post.py \"Your post content\"")
        sys.exit(1)
    post(" ".join(sys.argv[1:]))
