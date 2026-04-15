"""Create Odoo Invoice"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin'
password = 'admin'

print("=== Creating Invoice in Odoo ===\n")

try:
    # Connect
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    user_agent_env = {'application_name': 'AI Employee MCP'}
    uid = common.authenticate(db, username, password, user_agent_env)
    
    if not uid:
        print("❌ Authentication failed")
        exit(1)
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Step 1: Create a partner (customer)
    print("1. Creating customer...")
    partner_id = models.execute_kw(db, uid, password, 'res.partner', 'create', [{
        'name': 'Test Client AI Employee',
        'email': 'client@aiemployee.com',
        'company_type': 'company',
        'customer_rank': 1,
    }])
    print(f"   ✅ Customer created: ID {partner_id}")
    
    # Step 2: Create invoice
    print("\n2. Creating invoice...")
    invoice_id = models.execute_kw(db, uid, password, 'account.move', 'create', [{
        'move_type': 'out_invoice',
        'partner_id': partner_id,
        'invoice_line_ids': [(0, 0, {
            'name': 'AI Employee Gold Tier Setup - Consulting Services',
            'quantity': 1,
            'price_unit': 5000.00,
        })]
    }])
    print(f"   ✅ Invoice created: ID {invoice_id}")
    
    # Step 3: Post invoice (confirm)
    print("\n3. Posting invoice...")
    models.execute_kw(db, uid, password, 'account.move', 'action_post', [[invoice_id]])
    print(f"   ✅ Invoice posted!")
    
    # Step 4: Get invoice details
    print("\n4. Invoice details:")
    invoice = models.execute_kw(db, uid, password, 'account.move', 'search_read',
                                [[['id', '=', invoice_id]]],
                                {'fields': ['name', 'partner_id', 'amount_total', 'state', 'invoice_date']})
    
    if invoice:
        inv = invoice[0]
        print(f"   Invoice Number: {inv['name']}")
        print(f"   Customer: {inv['partner_id'][1] if inv['partner_id'] else 'N/A'}")
        print(f"   Amount: ${inv['amount_total']:,.2f}")
        print(f"   Status: {inv['state']}")
        print(f"   Date: {inv['invoice_date']}")
    
    print("\n✅ SUCCESS! Invoice created in Odoo!")
    print(f"   View at: http://localhost:8069/web#action=144&id={invoice_id}&model=account.move")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure Invoicing app is installed in Odoo")
    print("2. Go to http://localhost:8069 and install 'Invoicing' app")
