"""
Quick LinkedIn Post - Simple and Fast
"""

import sys
from playwright.sync_api import sync_playwright

content = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Test post from AI Employee"

print("Connecting to Chrome...")

try:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp('http://localhost:9222')
        page = browser.contexts[0].pages[0]
        
        print("Going to LinkedIn...")
        page.goto('https://www.linkedin.com/feed/')
        page.wait_for_timeout(5000)
        
        print("Clicking post box...")
        page.click('[data-control-name="update-posts-share"]')
        page.wait_for_timeout(3000)
        
        print("Typing content...")
        page.keyboard.type(content, delay=50)
        page.wait_for_timeout(2000)
        
        print("Clicking Post...")
        page.evaluate('document.querySelector("button").click()')
        page.wait_for_timeout(5000)
        
        print("DONE! Check LinkedIn!")
        browser.close()
        
except Exception as e:
    print(f"Error: {e}")
