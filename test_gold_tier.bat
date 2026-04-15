@echo off
echo ========================================
echo  TEST GOLD TIER FEATURES
echo ========================================
echo.

echo [1/5] Testing Odoo MCP Server...
python mcp-servers/odoo-mcp/odoo_mcp_server.py get_summary --days 7
echo.

echo [2/5] Testing Social Media MCP Server...
python mcp-servers/social-mcp/social_mcp_server.py get_summary --days 7
echo.

echo [3/5] Testing Twitter MCP Server...
python mcp-servers/twitter-mcp/twitter_mcp_server.py get_summary --days 7
echo.

echo [4/5] Testing CEO Briefing Generator...
python scripts/ceo_briefing_generator.py Vault --days 7
echo.

echo [5/5] Testing Audit Logger...
python scripts/audit_logger.py Vault get_metrics --days 7
echo.

echo ========================================
echo  GOLD TIER TEST COMPLETE
echo ========================================
echo.
pause
