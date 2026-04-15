"""Create Simple Partner in Odoo"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin'
password = 'admin'

print("=== Testing Odoo Backend - Create Partner ===\n")

try:
    # Connect
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    user_agent_env = {'application_name': 'AI Employee MCP'}
    uid = common.authenticate(db, username, password, user_agent_env)
    
    if not uid:
        print("❌ Authentication failed")
        exit(1)
    
    print(f"✅ Connected to Odoo (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Create a simple partner (contact)
    print("\nCreating contact...")
    partner_id = models.execute_kw(db, uid, password, 'res.partner', 'create', [{
        'name': 'AI Employee Test Client',
        'email': 'test@aiemployee.com',
    }])
    print(f"✅ Contact created: ID {partner_id}")
    
    # Read it back
    print("\nReading contact...")
    partner = models.execute_kw(db, uid, password, 'res.partner', 'search_read',
                                [[['id', '=', partner_id]]],
                                {'fields': ['name', 'email']})
    
    if partner:
        print(f"   Name: {partner[0]['name']}")
        print(f"   Email: {partner[0]['email']}")
    
    print("\n✅ Odoo Backend is WORKING!")
    print("\n⚠️  To create invoices, install the Invoicing app:")
    print("   1. Go to http://localhost:8069")
    print("   2. Click on 'Apps'")
    print("   3. Search for 'Invoicing'")
    print("   4. Click 'Install'")
    
except Exception as e:
    print(f"❌ Error: {e}")
