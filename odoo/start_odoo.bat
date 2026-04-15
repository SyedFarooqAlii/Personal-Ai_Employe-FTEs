@echo off
echo ========================================
echo  START ODOO
echo ========================================
echo.

REM Check Docker
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running!
    pause
    exit /b 1
)

echo Starting Odoo containers...
docker-compose up -d

echo.
echo Waiting 30 seconds for Odoo to initialize...
timeout /t 30 /nobreak

echo.
echo Opening Odoo in browser...
start http://localhost:8069

echo.
echo ========================================
echo Odoo is starting at: http://localhost:8069
echo ========================================
echo.
echo First time setup:
echo   1. Create database: odoo_db
echo   2. Set admin password
echo   3. Install Accounting app
echo.
echo Test connection:
echo   python mcp-servers/odoo-mcp/odoo_mcp_server.py get_summary
echo.
pause
