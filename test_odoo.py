"""Test Odoo Connection"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin'
password = 'admin'

print("=== Testing Odoo Connection ===\n")

try:
    # Test connection
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    user_agent_env = {'application_name': 'AI Employee MCP'}
    uid = common.authenticate(db, username, password, user_agent_env)
    
    if uid:
        print(f"✅ SUCCESS! Connected to Odoo")
        print(f"   User ID: {uid}")
        
        # Get user info
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        user = models.execute_kw(db, uid, password, 'res.users', 'search_read', 
                                 [[['id', '=', uid]]], 
                                 {'fields': ['name', 'login']})
        print(f"   User Name: {user[0]['name']}")
        print(f"   Login: {user[0]['login']}")
        
        # Check if Invoicing app is installed
        modules = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read',
                                    [[['name', '=', 'account'], ['state', '=', 'installed']]],
                                    {'fields': ['name', 'string']})
        
        if modules:
            print(f"\n✅ Invoicing App: INSTALLED")
        else:
            print(f"\n⚠️  Invoicing App: NOT INSTALLED")
            print("   Go to http://localhost:8069 and install the Invoicing app")
        
        # Try to get invoices
        try:
            invoices = models.execute_kw(db, uid, password, 'account.move', 'search_read',
                                         [[['move_type', '=', 'out_invoice']]],
                                         {'fields': ['name', 'partner_id', 'amount_total', 'state']})
            print(f"\n📊 Existing Invoices: {len(invoices)}")
            for inv in invoices[:5]:
                print(f"   - {inv['name']}: ${inv['amount_total']} ({inv['state']})")
        except Exception as e:
            print(f"\n⚠️  Could not read invoices: {e}")
            print("   Install Invoicing app first!")
        
    else:
        print("❌ Authentication failed - returned uid=0")
        print("   Check your credentials")
        
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure Odoo is running: docker ps")
    print("2. Check database exists: http://localhost:8069/web/database/manager")
    print("3. Verify credentials (admin/admin)")
