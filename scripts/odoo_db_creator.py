#!/usr/bin/env python3
"""
Odoo Invoice Creator - Full Automated
Creates database, installs accounting, creates invoice - all via scripts
"""
import os
import xmlrpc.client
import requests
import time
from datetime import datetime

URL = os.environ.get("ODOO_URL", "http://localhost:8069")
DB = os.environ.get("ODOO_DB", "ai_employee_db")
MASTER_PWD = os.environ.get("ODOO_MASTER_PASSWORD", "admin123")
EMAIL = os.environ.get("ODOO_USERNAME", "admin")
PASSWORD = os.environ.get("ODOO_PASSWORD", "admin123")

def create_database():
    """Create database via HTTP"""
    print("📦 Creating database...")
    
    create_url = f"{URL}/web/database/create"
    data = {
        'master_pwd': MASTER_PWD,
        'name': DB,
        'login': EMAIL,
        'password': PASSWORD,
        'lang': 'en_US',
        'country_code': 'PK',
    }
    
    try:
        response = requests.post(create_url, data=data, timeout=120)
        if response.status_code in [200, 302, 303]:
            print("✅ Database created!")
            return True
    except:
        pass
    
    # Check if already exists
    try:
        common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
        uid = common.authenticate(DB, EMAIL, PASSWORD, {})
        if uid:
            print("✅ Database already exists!")
            return True
    except:
        pass
    
    return False

def install_invoicing():
    """Install Invoicing app"""
    print("\n📊 Installing Invoicing app...")
    
    try:
        common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
        uid = common.authenticate(DB, EMAIL, PASSWORD, {})
        
        if not uid:
            print("⚠️ Cannot authenticate yet - database may be initializing")
            return False
        
        print(f"✅ Authenticated! UID: {uid}")
        
        models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
        
        # Search for account module
        module_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'search',
            [[['name', 'in', ['account', 'account_accountant', 'invoicing']]]]
        )
        
        if not module_ids:
            print("⚠️ No accounting module found")
            return False
        
        print(f"Found modules: {module_ids}")
        
        # Install first available
        for mod_id in module_ids:
            module = models.execute_kw(
                DB, uid, PASSWORD,
                'ir.module.module', 'read',
                [mod_id, ['name', 'state']]
            )
            
            if module and module[0]['state'] == 'installed':
                print(f"✅ {module[0]['name']} already installed!")
                return True
            
            print(f"Installing {module[0]['name']}...")
            try:
                models.execute_kw(
                    DB, uid, PASSWORD,
                    'ir.module.module', 'button_immediate_install',
                    [mod_id]
                )
                print("⏳ Installing... (wait 30 seconds)")
                time.sleep(30)
                
                # Check status
                module = models.execute_kw(
                    DB, uid, PASSWORD,
                    'ir.module.module', 'read',
                    [mod_id, ['state']]
                )
                
                if module and module[0]['state'] == 'installed':
                    print("✅ Module installed!")
                    return True
                else:
                    print("⏳ Installation in progress...")
                    return True
                    
            except Exception as e:
                print(f"⚠️ Install error: {e}")
                continue
        
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_invoice():
    """Create test invoice"""
    print("\n📄 Creating invoice...")
    
    try:
        common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
        uid = common.authenticate(DB, EMAIL, PASSWORD, {})
        
        if not uid:
            print("❌ Authentication failed")
            return False
        
        models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
        
        # Create customer
        partner_id = models.execute_kw(
            DB, uid, PASSWORD,
            'res.partner', 'create',
            [{
                'name': 'Hackathon Test Client',
                'email': 'client@example.com',
                'phone': '+92-300-1234567',
            }]
        )
        print(f"✅ Customer created: ID {partner_id}")
        
        # Create invoice
        today = datetime.now().strftime('%Y-%m-%d')
        
        invoice_id = models.execute_kw(
            DB, uid, PASSWORD,
            'account.move', 'create',
            [{
                'move_type': 'out_invoice',
                'partner_id': partner_id,
                'invoice_date': today,
                'invoice_line_ids': [
                    (0, 0, {
                        'name': 'AI Employee Services - Hackathon Demo',
                        'quantity': 1,
                        'price_unit': 200.00,
                    }),
                ],
            }]
        )
        print(f"✅ Invoice created: ID {invoice_id}")
        
        # Confirm
        models.execute_kw(
            DB, uid, PASSWORD,
            'account.move', 'action_post',
            [[invoice_id]]
        )
        print("✅ Invoice POSTED!")
        
        # Get details
        invoice = models.execute_kw(
            DB, uid, PASSWORD,
            'account.move', 'read',
            [[invoice_id]],
            {'fields': ['name', 'amount_total', 'state', 'payment_state']}
        )
        
        inv = invoice[0]
        print("\n" + "="*50)
        print("📄 INVOICE CREATED!")
        print("="*50)
        print(f"Invoice #: {inv['name']}")
        print(f"Amount: ${inv['amount_total']:,.2f}")
        print(f"Status: {inv['state'].upper()}")
        print(f"Payment: {inv['payment_state'].upper()}")
        print("="*50)
        
        # Save record
        filename = f"/mnt/d/AI_Employee/Done/INVOICE_{inv['name']}_{datetime.now().strftime('%Y%m%d')}.md"
        with open(filename, 'w') as f:
            f.write(f"""---
type: invoice
created: {datetime.now().isoformat()}
invoice_number: {inv['name']}
amount: ${inv['amount_total']:,.2f}
status: {inv['state']}
---

# Invoice Created Successfully!

- **Invoice:** {inv['name']}
- **Amount:** ${inv['amount_total']:,.2f}
- **Status:** {inv['state'].upper()}
- **Date:** {today}

*Created by AI Employee - Hackathon Demo*
""")
        
        print(f"\n📄 Saved: {filename}")
        
        return True
        
    except Exception as e:
        print(f"❌ Invoice error: {e}")
        print("\n💡 Accounting module may not be installed yet")
        print("   Wait 1-2 minutes and try again")
        return False

if __name__ == "__main__":
    print("="*50)
    print("🤖 AI EMPLOYEE - ODOO INVOICE CREATOR")
    print("="*50)
    print()
    
    # Step 1: Create database
    if not create_database():
        print("\n❌ Database creation failed!")
        exit(1)
    
    time.sleep(5)
    
    # Step 2: Install invoicing
    if not install_invoicing():
        print("\n⚠️ Could not auto-install invoicing")
        print("\n📝 MANUAL:")
        print("1. Open: http://localhost:8069")
        print("2. Login: admin / admin123")
        print("3. Apps → Search 'Invoicing' → Install")
        print("4. Run this script again")
    else:
        time.sleep(5)
        
        # Step 3: Create invoice
        if create_invoice():
            print("\n🎉 INVOICE CREATED SUCCESSFULLY!")
        else:
            print("\n⏳ Wait 2 minutes, then run again:")
            print("   python scripts/odoo_db_creator.py")
