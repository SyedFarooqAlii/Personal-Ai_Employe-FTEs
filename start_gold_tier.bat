@echo off
echo ========================================
echo  GOLD TIER - QUICK START
echo ========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker Desktop.
    pause
    exit /b 1
)

echo [1/4] Starting Odoo Docker containers...
cd odoo
start "Odoo Containers" cmd /k "docker-compose up -d"
cd ..

echo [2/4] Waiting for Odoo to initialize (30 seconds)...
timeout /t 30 /nobreak >nul

echo [3/4] Opening Odoo in browser...
start http://localhost:8069

echo [4/4] Starting Watchers...
echo.
echo ========================================
echo  OPEN THESE TERMINALS MANUALLY:
echo ========================================
echo.
echo Terminal 1 - Gmail Watcher:
echo   python scripts/gmail_watcher.py
echo.
echo Terminal 2 - Filesystem Watcher:
echo   python scripts/filesystem_watcher.py Vault
echo.
echo Terminal 3 - LinkedIn Watcher:
echo   python scripts/linkedin_watcher.py Vault --interval 300
echo.
echo Terminal 4 - Orchestrator:
echo   python scripts/orchestrator.py Vault --continuous --interval 60
echo.
echo ========================================
echo  GOLD TIER TEST COMMANDS:
echo ========================================
echo.
echo Test Odoo MCP:
echo   python mcp-servers/odoo-mcp/odoo_mcp_server.py get_summary
echo.
echo Test Social Media MCP:
echo   python mcp-servers/social-mcp/social_mcp_server.py get_summary
echo.
echo Test CEO Briefing:
echo   python scripts/ceo_briefing_generator.py Vault --days 7
echo.
echo Test Audit Logger:
echo   python scripts/audit_logger.py Vault get_metrics --days 7
echo.
echo ========================================
echo.
echo Odoo is starting at: http://localhost:8069
echo Initial setup: Create database 'odoo_db' and install Accounting app
echo.
pause
