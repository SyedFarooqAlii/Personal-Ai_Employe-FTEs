@echo off
echo ============================================================
echo LinkedIn Auto Post - Setup
echo ============================================================
echo.
echo This will open Chrome with debugging enabled.
echo.
echo AFTER Chrome opens:
echo 1. Login to LinkedIn (if not already logged in)
echo 2. Wait until you see your feed
echo 3. Run: python do_post.py "Your post content"
echo.
echo Starting Chrome...
echo.

start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\linkedin_auto_session" --disable-blink-features=AutomationControlled https://www.linkedin.com/feed/

echo Chrome is starting...
echo.
echo Waiting 30 seconds for Chrome to fully load...
timeout /t 30 /nobreak >nul

echo.
echo ============================================================
echo NOW OPEN ANOTHER COMMAND WINDOW AND RUN:
echo ============================================================
echo.
echo   python do_post.py "Your post content here"
echo.
echo ============================================================
