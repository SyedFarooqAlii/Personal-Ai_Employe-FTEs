"""
LinkedIn JavaScript Auto Post - Most Reliable
Uses JavaScript to directly create posts - no clicking needed!
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def post(content):
    print("=" * 70)
    print("LINKEDIN JAVASCRIPT AUTO POST")
    print("=" * 70)
    print()
    print("Opening Chrome... WATCH THE BROWSER!")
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
        
        # Go to LinkedIn post creation page directly
        print("Going to LinkedIn...")
        page.goto('https://www.linkedin.com/feed/', timeout=90000)
        page.wait_for_timeout(10000)
        
        # Check if logged in
        print("Checking login...")
        try:
            page.wait_for_selector('[data-control-name="nav_digest"]', timeout=15000)
            print("[OK] Logged in!")
        except:
            print("[WARN] May not be logged in")
            page.wait_for_timeout(5000)
        
        # Use JavaScript to create and submit post
        print()
        print("Creating post with JavaScript...")
        print("(Watch the browser - content will appear!)")
        print()
        
        # JavaScript to create post
        js_code = f'''
        () => {{
            // Find the post textbox
            const textbox = document.querySelector('div[contenteditable="true"][role="textbox"]');
            if (textbox) {{
                // Set the content
                textbox.innerText = "{content.replace('\n', ' ')}";
                
                // Trigger input events
                textbox.dispatchEvent(new Event('input', {{ bubbles: true }}));
                textbox.dispatchEvent(new Event('change', {{ bubbles: true }}));
                
                // Wait a bit then click post
                setTimeout(() => {{
                    const buttons = document.querySelectorAll('button');
                    for (let btn of buttons) {{
                        if (btn.textContent.includes('Post') && btn.textContent.includes('Notify')) {{
                            btn.click();
                            console.log('Post clicked!');
                            return true;
                        }}
                    }}
                    // Try any Post button
                    for (let btn of buttons) {{
                        if (btn.textContent.trim() === 'Post') {{
                            btn.click();
                            console.log('Post clicked (fallback)!');
                            return true;
                        }}
                    }}
                }}, 2000);
                
                return true;
            }}
            return false;
        }}
        '''
        
        result = page.evaluate(js_code)
        
        if result:
            print("[OK] JavaScript executed")
        else:
            print("[WARN] Textbox not found - trying alternative...")
            # Fallback: Just navigate and let user see
            page.keyboard.press('Tab')
            page.keyboard.press('Tab')
            page.keyboard.press('Enter')
        
        # Wait for post to submit
        print("Waiting for post to submit...")
        page.wait_for_timeout(20000)
        
        # Take screenshot
        page.screenshot(path='js_post_proof.png')
        print("[OK] Screenshot saved: js_post_proof.png")
        
        print()
        print("=" * 70)
        print("Post operation complete!")
        print("=" * 70)
        print()
        print(f"Content: {content[:80]}...")
        print()
        print("Check your LinkedIn profile:")
        print("https://www.linkedin.com/feed/")
        print()
        print("Look for your recent posts!")
        
        browser.close()
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python js_post.py \"Your post content\"")
        sys.exit(1)
    
    content = " ".join(sys.argv[1:])
    
    if len(content) > 3000:
        print("[ERROR] Content too long (max 3000 chars)")
        sys.exit(1)
    
    post(content)
