"""
Simple Accounting Module - Gold Tier Alternative

Local SQLite-based accounting system for when Odoo Docker is not available.
Provides similar functionality to Odoo MCP but without Docker dependency.

Features:
- Create and track invoices
- Log payments
- Generate financial reports
- Store data in local SQLite database

Usage:
    python simple_accounting.py create_invoice --partner "Client" --email "client@example.com" --amount 1000
    python simple_accounting.py log_payment --invoice_id 1 --amount 1000
    python simple_accounting.py get_summary --days 30
"""

import sys
import json
import logging
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
import os

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('SimpleAccounting')


class SimpleAccounting:
    """Simple SQLite-based accounting system."""

    def __init__(self, db_path: str = None):
        """
        Initialize accounting system.
        
        Args:
            db_path: Path to SQLite database file
        """
        if db_path:
            self.db_path = Path(db_path)
        else:
            vault_path = Path(os.getenv('VAULT_PATH', 'Vault'))
            self.db_path = vault_path / 'accounting.db'
        
        self._init_db()
        logger.info(f"Simple Accounting initialized: {self.db_path}")

    def _init_db(self):
        """Initialize database tables."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS partners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                is_customer INTEGER DEFAULT 1,
                is_vendor INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                partner_id INTEGER,
                invoice_number TEXT,
                amount REAL,
                description TEXT,
                invoice_date DATE,
                due_date DATE,
                status TEXT DEFAULT 'draft',
                amount_paid REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (partner_id) REFERENCES partners(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER,
                amount REAL,
                payment_date DATE,
                reference TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id)
            )
        ''')
        
        conn.commit()
        conn.close()

    def create_partner(self, name: str, email: str = None, 
                       phone: str = None, is_customer: bool = True) -> Dict[str, Any]:
        """Create a new partner (customer/vendor)."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO partners (name, email, phone, is_customer, is_vendor)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, email, phone, 1 if is_customer else 0, 0 if is_customer else 1))
        
        partner_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Created partner: {name} (ID: {partner_id})")
        
        return {
            'success': True,
            'partner_id': partner_id,
            'name': name,
            'email': email
        }

    def get_partner(self, email: str = None, name: str = None) -> Optional[Dict]:
        """Find a partner by email or name."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if email:
            cursor.execute('SELECT * FROM partners WHERE email = ?', (email,))
        elif name:
            cursor.execute('SELECT * FROM partners WHERE name LIKE ?', (f'%{name}%',))
        else:
            return None
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None

    def create_invoice(self, partner_id: int = None, partner_email: str = None,
                       amount: float = 0.0, description: str = "Services",
                       invoice_date: str = None, due_days: int = 30) -> Dict[str, Any]:
        """Create a customer invoice."""
        # Find or create partner
        if not partner_id:
            if partner_email:
                partner = self.get_partner(email=partner_email)
                if partner:
                    partner_id = partner['id']
                else:
                    result = self.create_partner(name=partner_email.split('@')[0], email=partner_email)
                    partner_id = result.get('partner_id')
            else:
                return {'success': False, 'error': 'Partner ID or email required'}
        
        # Calculate dates
        if invoice_date:
            inv_date = invoice_date
        else:
            inv_date = datetime.now().strftime('%Y-%m-%d')
        
        due_date = (datetime.now() + timedelta(days=due_days)).strftime('%Y-%m-%d')
        
        # Generate invoice number
        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{partner_id:04d}"
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO invoices (partner_id, invoice_number, amount, description, invoice_date, due_date, status)
            VALUES (?, ?, ?, ?, ?, ?, 'posted')
        ''', (partner_id, invoice_number, amount, description, inv_date, due_date))
        
        invoice_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Created invoice: {invoice_number} (ID: {invoice_id}) for ${amount}")
        
        return {
            'success': True,
            'invoice_id': invoice_id,
            'invoice_number': invoice_number,
            'partner_id': partner_id,
            'amount': amount,
            'due_date': due_date
        }

    def log_payment(self, invoice_id: int, amount: float = None,
                    reference: str = "Payment received",
                    payment_date: str = None) -> Dict[str, Any]:
        """Log a payment for an invoice."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get invoice
        cursor.execute('SELECT * FROM invoices WHERE id = ?', (invoice_id,))
        invoice = cursor.fetchone()
        
        if not invoice:
            conn.close()
            return {'success': False, 'error': f'Invoice {invoice_id} not found'}
        
        invoice = dict(invoice)
        payment_amount = amount if amount else (invoice['amount'] - invoice['amount_paid'])
        
        if not payment_date:
            payment_date = datetime.now().strftime('%Y-%m-%d')
        
        # Create payment record
        cursor.execute('''
            INSERT INTO payments (invoice_id, amount, payment_date, reference)
            VALUES (?, ?, ?, ?)
        ''', (invoice_id, payment_amount, payment_date, reference))
        
        payment_id = cursor.lastrowid
        
        # Update invoice
        new_paid = invoice['amount_paid'] + payment_amount
        status = 'paid' if new_paid >= invoice['amount'] else 'partial'
        
        cursor.execute('''
            UPDATE invoices SET amount_paid = ?, status = ? WHERE id = ?
        ''', (new_paid, status, invoice_id))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Logged payment of ${payment_amount} for invoice {invoice_id}")
        
        return {
            'success': True,
            'payment_id': payment_id,
            'amount': payment_amount,
            'invoice_id': invoice_id,
            'remaining': invoice['amount'] - new_paid
        }

    def get_financial_summary(self, days: int = 30) -> Dict[str, Any]:
        """Get financial summary for the period."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        date_to = datetime.now().strftime('%Y-%m-%d')
        
        # Get invoices
        cursor.execute('''
            SELECT SUM(amount) as total_revenue, COUNT(*) as invoice_count
            FROM invoices
            WHERE invoice_date >= ? AND invoice_date <= ? AND status != 'draft'
        ''', (date_from, date_to))
        revenue_row = cursor.fetchone()
        
        # Get payments
        cursor.execute('''
            SELECT SUM(amount) as total_received, COUNT(*) as payment_count
            FROM payments
            WHERE payment_date >= ? AND payment_date <= ?
        ''', (date_from, date_to))
        payment_row = cursor.fetchone()
        
        # Get outstanding
        cursor.execute('''
            SELECT SUM(amount - amount_paid) as outstanding
            FROM invoices
            WHERE status != 'paid' AND status != 'draft'
        ''')
        outstanding_row = cursor.fetchone()
        
        conn.close()
        
        total_revenue = revenue_row['total_revenue'] or 0
        total_received = payment_row['total_received'] or 0
        outstanding = outstanding_row['outstanding'] or 0
        
        return {
            'success': True,
            'period': {
                'from': date_from,
                'to': date_to,
                'days': days
            },
            'revenue': {
                'total': total_revenue,
                'invoices_count': revenue_row['invoice_count'] or 0
            },
            'payments': {
                'received': total_received,
                'payments_count': payment_row['payment_count'] or 0
            },
            'receivables': {
                'outstanding': outstanding
            },
            'summary': {
                'net_profit': total_revenue,  # Simplified
                'collection_rate': (total_received / total_revenue * 100) if total_revenue > 0 else 0
            }
        }

    def get_outstanding_invoices(self) -> List[Dict]:
        """Get list of unpaid invoices."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT i.*, p.name as partner_name, p.email as partner_email
            FROM invoices i
            JOIN partners p ON i.partner_id = p.id
            WHERE i.status != 'paid' AND i.status != 'draft'
            ORDER BY i.due_date
        ''')
        
        invoices = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return invoices


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Simple Accounting Module - Gold Tier Alternative")
        print()
        print("Usage: python simple_accounting.py <command> [options]")
        print()
        print("Commands:")
        print("  create_invoice --partner <name> --email <email> --amount <amount> --description <desc>")
        print("  log_payment --invoice_id <id> --amount <amount> --reference <ref>")
        print("  get_summary [--days 30]")
        print("  create_partner --name <name> --email <email>")
        print("  get_outstanding")
        print()
        print("Note: This is a lightweight alternative to Odoo.")
        print("Data is stored in Vault/accounting.db")
        sys.exit(1)

    command = sys.argv[1]

    # Parse keyword arguments
    kwargs = {}
    for i in range(2, len(sys.argv), 2):
        if i + 1 < len(sys.argv):
            key = sys.argv[i].replace('--', '')
            value = sys.argv[i + 1]
            try:
                if '.' in value:
                    kwargs[key] = float(value)
                else:
                    kwargs[key] = int(value)
            except ValueError:
                kwargs[key] = value

    try:
        accounting = SimpleAccounting()

        if command == 'create_invoice':
            result = accounting.create_invoice(**kwargs)
        elif command == 'log_payment':
            result = accounting.log_payment(**kwargs)
        elif command == 'get_summary':
            days = kwargs.get('days', 30)
            result = accounting.get_financial_summary(days=days)
        elif command == 'create_partner':
            result = accounting.create_partner(**kwargs)
        elif command == 'get_outstanding':
            result = accounting.get_outstanding_invoices()
        else:
            print(f"[ERROR] Unknown command: {command}")
            sys.exit(1)

        if result.get('success'):
            print(f"[OK] {json.dumps(result, indent=2)}")
        else:
            print(f"[ERROR] {result.get('error', 'Unknown error')}")
            sys.exit(1)

    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
