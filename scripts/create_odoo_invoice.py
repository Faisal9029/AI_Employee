#!/usr/bin/env python3
"""
Odoo Invoice Creator - AI Employee
Creates and sends invoice via Odoo XML-RPC
"""
import xmlrpc.client
import sys
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime

# Configuration - override via environment variables, don't hardcode secrets
URL = os.environ.get("ODOO_URL", "http://localhost:8069")
DB = os.environ.get("ODOO_DB", "ai_employee_db")
USERNAME = os.environ.get("ODOO_USERNAME", "admin")
PASSWORD = os.environ.get("ODOO_PASSWORD", "admin123")

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "faisalsharif0344@gmail.com")
SENDER_PASSWORD = os.environ.get("SENDER_APP_PASSWORD", "")  # Gmail app password

def connect_to_odoo():
    """Connect and authenticate to Odoo"""
    print("🔌 Connecting to Odoo...")
    
    try:
        common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
        uid = common.authenticate(DB, USERNAME, PASSWORD, {})
        
        if uid:
            print(f"✅ Connected! User ID: {uid}")
            return uid, common
        else:
            print("❌ Authentication failed")
            return None, None
    except Exception as e:
        print(f"❌ Connection error: {e}")
        print("\n💡 Database may not exist. Create it at:")
        print(f"   {URL}/web/database/manager")
        return None, None

def create_customer(models, uid):
    """Create a test customer"""
    print("\n👤 Creating customer...")
    
    partner_id = models.execute_kw(DB, uid, PASSWORD,
        'res.partner', 'create',
        [{
            'name': 'Test Client - Hackathon',
            'email': 'test@example.com',
            'phone': '+92 300 1234567',
            'company_type': 'company',
            'street': '123 Business Street',
            'city': 'Karachi',
            'country_id': False,  # Will use default
        }]
    )
    
    print(f"✅ Customer created! ID: {partner_id}")
    return partner_id

def create_product(models, uid):
    """Create a test product/service"""
    print("\n📦 Creating product...")
    
    product_id = models.execute_kw(DB, uid, PASSWORD,
        'product.product', 'create',
        [{
            'name': 'Test Service',
            'type': 'service',
            'list_price': 200.00,
            'description': 'AI Employee hackathon test service',
        }]
    )
    
    print(f"✅ Product created! ID: {product_id}")
    return product_id

def create_invoice(models, uid, partner_id, product_id):
    """Create invoice in Odoo"""
    print("\n📄 Creating invoice...")
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    invoice_id = models.execute_kw(DB, uid, PASSWORD,
        'account.move', 'create',
        [{
            'move_type': 'out_invoice',
            'partner_id': partner_id,
            'invoice_date': today,
            'invoice_line_ids': [
                (0, 0, {
                    'product_id': product_id,
                    'name': 'Test Service - AI Employee Hackathon',
                    'quantity': 1,
                    'price_unit': 200.00,
                    'account_id': False,  # Will use default
                }),
            ],
        }]
    )
    
    print(f"✅ Invoice created! ID: {invoice_id}")
    return invoice_id

def confirm_invoice(models, uid, invoice_id):
    """Confirm/post the invoice"""
    print("\n✅ Confirming invoice...")
    
    try:
        models.execute_kw(DB, uid, PASSWORD,
            'account.move', 'action_post',
            [[invoice_id]]
        )
        print("✅ Invoice POSTED (Confirmed)")
        return True
    except Exception as e:
        print(f"⚠️ Could not confirm: {e}")
        return False

def get_invoice_details(models, uid, invoice_id):
    """Get invoice details"""
    invoice = models.execute_kw(DB, uid, PASSWORD,
        'account.move', 'read',
        [[invoice_id]],
        {'fields': ['name', 'partner_id', 'amount_total', 'state', 'invoice_date', 'payment_state']}
    )
    
    if invoice:
        inv = invoice[0]
        print("\n" + "=" * 50)
        print("📄 INVOICE DETAILS")
        print("=" * 50)
        print(f"Invoice Number: {inv['name']}")
        print(f"Customer ID: {inv['partner_id'][0] if inv['partner_id'] else 'N/A'}")
        print(f"Date: {inv['invoice_date']}")
        print(f"Amount: ${inv['amount_total']:,.2f}")
        print(f"Status: {inv['state'].upper()}")
        print(f"Payment: {inv['payment_state'].upper()}")
        print("=" * 50)
        return inv
    return None

def send_invoice_email(invoice_number, recipient_email):
    """Send invoice via email"""
    print(f"\n📧 Sending invoice to {recipient_email}...")
    
    if not SENDER_PASSWORD:
        print("⚠️ Email password not configured. Skipping email send.")
        print("   Set SENDER_PASSWORD in script or use app password.")
        return False
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = f"Invoice {invoice_number} from AI Employee"
        
        body = f"""
Dear Client,

Please find attached invoice {invoice_number} for our services.

Amount: $200.00
Due Date: 30 days from invoice date

Thank you for your business!

Best regards,
AI Employee Team
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print("✅ Invoice email sent!")
        return True
        
    except Exception as e:
        print(f"⚠️ Email error: {e}")
        return False

def save_invoice_record(invoice_details):
    """Save invoice details to Done folder"""
    if not invoice_details:
        return
    
    filename = f"/mnt/d/AI_Employee/Done/INVOICE_{invoice_details['name']}_{datetime.now().strftime('%Y%m%d')}.md"
    
    content = f"""---
type: invoice
created: {datetime.now().isoformat()}
invoice_number: {invoice_details['name']}
amount: ${invoice_details['amount_total']:,.2f}
status: {invoice_details['state']}
payment_status: {invoice_details['payment_state']}
---

# Invoice Created in Odoo

## Details
- **Invoice Number:** {invoice_details['name']}
- **Customer:** Test Client - Hackathon
- **Amount:** ${invoice_details['amount_total']:,.2f}
- **Date:** {invoice_details['invoice_date']}
- **Status:** {invoice_details['state'].upper()}
- **Payment:** {invoice_details['payment_state'].upper()}

## Description
Test Service - AI Employee Hackathon

---
*Created by AI Employee via XML-RPC*
"""
    
    with open(filename, 'w') as f:
        f.write(content)
    
    print(f"📄 Invoice record saved: {filename}")

def main():
    print("=" * 50)
    print("🤖 AI EMPLOYEE - ODOO INVOICE CREATOR")
    print("=" * 50)
    
    # Connect to Odoo
    uid, common = connect_to_odoo()
    
    if not uid:
        print("\n❌ DATABASE SETUP REQUIRED")
        print(f"1. Open: {URL}/web/database/manager")
        print("2. Create database: ai_employee_db")
        print("3. Set admin password: admin123")
        print("4. Install Accounting module")
        print("5. Run this script again")
        return False
    
    models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
    
    # Create customer
    partner_id = create_customer(models, uid)
    
    # Create product
    product_id = create_product(models, uid)
    
    # Create invoice
    invoice_id = create_invoice(models, uid, partner_id, product_id)
    
    # Confirm invoice
    confirm_invoice(models, uid, invoice_id)
    
    # Get details
    invoice_details = get_invoice_details(models, uid, invoice_id)
    
    # Save record
    save_invoice_record(invoice_details)
    
    # Send email (optional)
    send_choice = input("\nSend invoice via email? (y/n): ").strip().lower()
    if send_choice == 'y':
        email = input("Enter recipient email: ").strip()
        send_invoice_email(invoice_details['name'] if invoice_details else 'UNKNOWN', email)
    
    print("\n" + "=" * 50)
    print("✅ INVOICE PROCESS COMPLETE")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
