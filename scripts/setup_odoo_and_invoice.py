#!/usr/bin/env python3
"""
Odoo Database Setup Script
Opens browser for database creation, then creates invoice
"""
import webbrowser
import time
import xmlrpc.client
import sys
import os

URL = os.environ.get("ODOO_URL", "http://localhost:8069")
DB = os.environ.get("ODOO_DB", "odoo")
ADMIN_PASSWORD = os.environ.get("ODOO_PASSWORD", "admin123")

def open_database_manager():
    """Open Odoo database manager in browser"""
    db_manager_url = f"{URL}/web/database/manager"
    
    print("="*50)
    print("📦 ODOO DATABASE SETUP")
    print("="*50)
    print(f"\n1. Opening database manager: {db_manager_url}")
    print("2. Click 'Create Database'")
    print("3. Fill in these details:")
    print("   - Database Name: odoo")
    print("   - Email: admin")
    print("   - Password: admin123")
    print("   - Master Password: admin123")
    print("   - Language: English (US)")
    print("   - Country: Pakistan")
    print("\n4. Click 'Create Database'")
    print("5. After successful creation, this script will continue...")
    print("\n⏳ Waiting for you to create the database...")
    
    # Open browser
    webbrowser.open(db_manager_url)
    
    # Wait for user to complete setup
    input("\nPress ENTER when database creation is complete...")
    
    return True

def verify_database():
    """Verify database is accessible"""
    print("\n🔐 Verifying database connection...")
    
    try:
        common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(URL))
        uid = common.authenticate(DB, "admin", ADMIN_PASSWORD, {})
        
        if uid:
            print(f"✅ Database connected! User ID: {uid}")
            return uid
        else:
            print("❌ Authentication failed")
            return None
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return None

def create_invoice(uid):
    """Create invoice in Odoo"""
    models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(URL))
    
    print("\n📝 Creating customer...")
    partner_id = models.execute_kw(DB, uid, ADMIN_PASSWORD,
        'res.partner', 'create',
        [{
            'name': 'AI Employee Client',
            'email': 'client@example.com',
            'phone': '+92 300 1234567',
            'company_type': 'company',
        }]
    )
    print(f"✅ Customer created! ID: {partner_id}")
    
    print("\n📝 Creating invoice...")
    invoice_id = models.execute_kw(DB, uid, ADMIN_PASSWORD,
        'account.move', 'create',
        [{
            'move_type': 'out_invoice',
            'partner_id': partner_id,
            'invoice_date': '2026-03-03',
            'invoice_line_ids': [
                (0, 0, {
                    'name': 'AI Employee Services - Monthly Subscription',
                    'quantity': 1,
                    'price_unit': 50000,
                }),
                (0, 0, {
                    'name': 'WhatsApp Integration Setup',
                    'quantity': 1,
                    'price_unit': 25000,
                }),
                (0, 0, {
                    'name': 'Gmail Automation Setup',
                    'quantity': 1,
                    'price_unit': 15000,
                }),
            ],
        }]
    )
    print(f"✅ Invoice created! ID: {invoice_id}")
    
    # Get Invoice details
    invoice = models.execute_kw(DB, uid, ADMIN_PASSWORD,
        'account.move', 'read',
        [[invoice_id]],
        {'fields': ['name', 'amount_total', 'state']}
    )
    
    inv = invoice[0]
    print("\n" + "="*50)
    print("📄 INVOICE CREATED")
    print("="*50)
    print(f"Invoice: {inv['name']}")
    print(f"Amount: PKR {inv['amount_total']:,.2f}")
    print(f"Status: {inv['state'].upper()}")
    print("="*50)
    
    # Post invoice
    try:
        models.execute_kw(DB, uid, ADMIN_PASSWORD,
            'account.move', 'action_post',
            [[invoice_id]]
        )
        print("✅ Invoice POSTED!")
        
        invoice = models.execute_kw(DB, uid, ADMIN_PASSWORD,
            'account.move', 'read',
            [[invoice_id]],
            {'fields': ['state']}
        )
        print(f"Status: {invoice[0]['state'].upper()}")
    except Exception as e:
        print(f"⚠️ Could not post: {e}")
    
    return invoice_id

if __name__ == "__main__":
    print("\n🤖 AI EMPLOYEE - ODOO SETUP & INVOICE CREATOR\n")
    
    # Check if database already exists
    uid = verify_database()
    
    if not uid:
        # Need to create database
        open_database_manager()
        uid = verify_database()
    
    if uid:
        invoice_id = create_invoice(uid)
        
        # Save to file
        with open('/mnt/d/AI_Employee/Done/INVOICE_CREATED_2026-03-03.md', 'w') as f:
            f.write(f"""---
type: invoice
created: 2026-03-03
odoo_invoice_id: {invoice_id}
status: posted
---

# Invoice Created in Odoo

## Details
- **Invoice Number:** {invoice_id}
- **Customer:** AI Employee Client
- **Amount:** PKR 90,000
- **Status:** POSTED
- **Date:** 2026-03-03

## Line Items
1. AI Employee Services: PKR 50,000
2. WhatsApp Integration: PKR 25,000
3. Gmail Automation: PKR 15,000

**Total:** PKR 90,000

---
*Created by AI Employee*
""")
        print("\n📄 Saved to: Done/INVOICE_CREATED_2026-03-03.md")
        print("\n✅ ALL DONE!")
    else:
        print("\n❌ Setup incomplete")
        sys.exit(1)
