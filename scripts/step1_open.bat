@echo off
echo ================================================================
echo LINKEDIN AUTO POST - STEP 1: Open Chrome with LinkedIn
echo ================================================================
echo.
echo This will open Chrome with LinkedIn.
echo.
echo AFTER IT OPENS:
echo 1. Login to LinkedIn (if not already logged in)
echo 2. Wait until you see your feed
echo 3. Run: python step2_post.py "Your post content"
echo.
echo ================================================================
echo.
echo Opening Chrome...
echo.

start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\li_auto" --disable-blink-features=AutomationControllected https://www.linkedin.com/feed/

echo.
echo Chrome is opening...
echo.
echo Waiting 20 seconds for Chrome to load...
timeout /t 20 /nobreak >nul

echo.
echo ================================================================
echo STEP 2: Now run this command to post:
echo ================================================================
echo.
echo   python step2_post.py "Your post content here"
echo.
echo ================================================================
echo.
