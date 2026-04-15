"""Test Odoo Connection"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'odoo_db'
username = 'syedfarooqali15@gmail.com'
password = '@FarooqAli14'

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    user_agent_env = {'application_name': 'Test'}
    uid = common.authenticate(db, username, password, user_agent_env)
    
    if uid:
        print(f"✅ SUCCESS! Connected to Odoo")
        print(f"User ID: {uid}")
        
        # Get user info
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        user = models.execute_kw(db, uid, password, 'res.users', 'search_read', 
                                 [[['id', '=', uid]]], 
                                 {'fields': ['name', 'login']})
        print(f"User Name: {user[0]['name']}")
        print(f"Login: {user[0]['login']}")
    else:
        print("❌ Authentication failed - returned uid=0")
        print("Check your credentials in Odoo")
        
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure Odoo is running: docker ps")
    print("2. Check if database exists: http://localhost:8069/web/database/manager")
    print("3. Verify credentials in Odoo login page")
