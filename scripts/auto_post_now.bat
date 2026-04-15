@echo off
echo ================================================================
echo LINKEDIN AUTO POST
echo ================================================================
echo.
echo This will automatically post to LinkedIn.
echo.
echo Make sure you have LinkedIn open in Chrome!
echo.
pause

python -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); b = p.chromium.connect_over_cdp('http://localhost:9222'); pg = b.contexts[0].pages[0]; pg.goto('https://www.linkedin.com/feed/'); pg.wait_for_timeout(3000); pg.click('[data-control-name=\"update-posts-share\"]'); pg.wait_for_timeout(3000); pg.keyboard.type('Excited to share my AI Employee project! Silver Tier complete! #AI #Automation #Productivity', delay=50); pg.wait_for_timeout(3000); pg.evaluate('document.querySelectorAll(\"button\").forEach(b => {if(b.textContent.includes(\"Post\")) b.click()})'); pg.wait_for_timeout(10000); b.close(); print('DONE! Check LinkedIn!')"

pause
