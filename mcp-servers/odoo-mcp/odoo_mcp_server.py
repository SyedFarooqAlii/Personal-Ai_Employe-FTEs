"""
Odoo MCP Server - Gold Tier

Model Context Protocol server for Odoo Community integration.
Provides accounting, invoicing, and business management capabilities via Odoo's JSON-RPC/XML-RPC APIs.

Usage:
    python odoo_mcp_server.py create_invoice --partner "Client Name" --email "client@example.com" --amount 1000 --description "Services"
    python odoo_mcp_server.py log_payment --invoice_id 123 --amount 1000 --reference "Payment received"
    python odoo_mcp_server.py get_summary
    python odoo_mcp_server.py create_partner --name "Company Name" --email "company@example.com"
"""

import sys
import json
import logging
import xmlrpc.client
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
import os

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('OdooMCP')


class OdooMCPServer:
    """Odoo MCP Server for accounting and business management."""

    def __init__(self, url: str = None, db: str = None, username: str = None, password: str = None):
        """
        Initialize Odoo connection.
        
        Args:
            url: Odoo server URL (default: http://localhost:8069)
            db: Database name (default: odoo_db)
            username: Username (default: admin)
            password: Password (default: admin)
        """
        self.url = url or os.getenv('ODOO_URL', 'http://localhost:8069')
        self.db = db or os.getenv('ODOO_DB', 'odoo_db')
        self.username = username or os.getenv('ODOO_USERNAME', 'admin')
        self.password = password or os.getenv('ODOO_PASSWORD', 'admin')
        
        self.uid = None
        self.common = None
        self.models = None
        
        self._connect()

    def _connect(self):
        """Connect to Odoo server."""
        try:
            # Common endpoint for authentication
            self.common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
            
            # Authenticate (Odoo 19+ requires user_agent_env parameter)
            user_agent_env = {'application_name': 'AI Employee MCP'}
            self.uid = self.common.authenticate(
                self.db, 
                self.username, 
                self.password,
                user_agent_env
            )
            
            if not self.uid:
                raise Exception("Authentication failed. Check credentials.")
            
            # Models endpoint for operations
            self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
            
            logger.info(f"Connected to Odoo: {self.url} (User ID: {self.uid})")
            
        except Exception as e:
            logger.error(f"Failed to connect to Odoo: {e}")
            raise

    def create_partner(self, name: str, email: str = None, phone: str = None, 
                       is_customer: bool = True, is_vendor: bool = False) -> Dict[str, Any]:
        """
        Create a new business partner (customer/vendor).
        
        Args:
            name: Partner name
            email: Email address
            phone: Phone number
            is_customer: Is a customer
            is_vendor: Is a vendor
            
        Returns:
            Partner ID and details
        """
        try:
            partner_data = {
                'name': name,
                'company_type': 'person' if '@' in (email or '') else 'company',
                'customer_rank': 1 if is_customer else 0,
                'supplier_rank': 1 if is_vendor else 0,
            }
            
            if email:
                partner_data['email'] = email
            if phone:
                partner_data['phone'] = phone
            
            partner_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.partner', 'create', [partner_data]
            )
            
            logger.info(f"Created partner: {name} (ID: {partner_id})")
            
            return {
                'success': True,
                'partner_id': partner_id,
                'name': name,
                'email': email
            }
            
        except Exception as e:
            logger.error(f"Error creating partner: {e}")
            return {'success': False, 'error': str(e)}

    def get_partner(self, email: str = None, name: str = None) -> Optional[Dict]:
        """Find a partner by email or name."""
        try:
            domain = []
            if email:
                domain.append(['email', '=', email])
            if name:
                domain.append(['name', 'ilike', name])
            
            partners = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.partner', 'search_read',
                [domain],
                {'fields': ['id', 'name', 'email', 'phone', 'customer_rank', 'supplier_rank'], 'limit': 1}
            )
            
            return partners[0] if partners else None
            
        except Exception as e:
            logger.error(f"Error finding partner: {e}")
            return None

    def create_invoice(self, partner_id: int = None, partner_email: str = None,
                       amount: float = 0.0, description: str = "Services",
                       invoice_date: str = None, due_days: int = 30) -> Dict[str, Any]:
        """
        Create a customer invoice.
        
        Args:
            partner_id: Existing partner ID
            partner_email: Email to find/create partner
            amount: Invoice amount (excluding tax)
            description: Invoice line description
            invoice_date: Invoice date (YYYY-MM-DD)
            due_days: Payment due days
            
        Returns:
            Invoice ID and details
        """
        try:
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
            
            # Parse invoice date
            if invoice_date:
                inv_date = invoice_date
            else:
                inv_date = datetime.now().strftime('%Y-%m-%d')
            
            # Calculate due date
            due_date = (datetime.now() + timedelta(days=due_days)).strftime('%Y-%m-%d')
            
            # Create invoice
            invoice_data = {
                'move_type': 'out_invoice',
                'partner_id': partner_id,
                'invoice_date': inv_date,
                'invoice_date_due': due_date,
                'invoice_line_ids': [(0, 0, {
                    'name': description,
                    'quantity': 1,
                    'price_unit': amount,
                })]
            }
            
            invoice_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'create', [invoice_data]
            )
            
            # Post invoice (confirm)
            self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'action_post', [[invoice_id]]
            )
            
            logger.info(f"Created invoice: {invoice_id} for ${amount}")
            
            return {
                'success': True,
                'invoice_id': invoice_id,
                'partner_id': partner_id,
                'amount': amount,
                'due_date': due_date
            }
            
        except Exception as e:
            logger.error(f"Error creating invoice: {e}")
            return {'success': False, 'error': str(e)}

    def log_payment(self, invoice_id: int, amount: float = None, 
                    reference: str = "Payment received",
                    payment_date: str = None) -> Dict[str, Any]:
        """
        Register a payment for an invoice.
        
        Args:
            invoice_id: Invoice ID
            amount: Payment amount (default: full invoice amount)
            reference: Payment reference
            payment_date: Payment date
            
        Returns:
            Payment registration result
        """
        try:
            # Get invoice details
            invoice = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'search_read',
                [[['id', '=', invoice_id]]],
                {'fields': ['amount_residual', 'currency_id', 'partner_id']}
            )
            
            if not invoice:
                return {'success': False, 'error': f'Invoice {invoice_id} not found'}
            
            inv = invoice[0]
            payment_amount = amount if amount else inv['amount_residual']
            
            # Create payment registration
            payment_data = {
                'move_ids': [(4, invoice_id)],
                'payment_method_line_id': 1,  # Manual method
                'payment_type': 'inbound',  # Receive payment
                'partner_type': 'customer',
                'partner_id': inv['partner_id'][0],
                'amount': payment_amount,
                'payment_date': payment_date or datetime.now().strftime('%Y-%m-%d'),
                'communication': reference
            }
            
            # Create payment
            payment_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.payment', 'create', [payment_data]
            )
            
            # Confirm payment
            self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.payment', 'action_post', [[payment_id]]
            )
            
            logger.info(f"Registered payment of ${payment_amount} for invoice {invoice_id}")
            
            return {
                'success': True,
                'payment_id': payment_id,
                'amount': payment_amount,
                'invoice_id': invoice_id
            }
            
        except Exception as e:
            logger.error(f"Error registering payment: {e}")
            return {'success': False, 'error': str(e)}

    def get_financial_summary(self, days: int = 30) -> Dict[str, Any]:
        """
        Get financial summary for the period.
        
        Args:
            days: Number of days to summarize
            
        Returns:
            Financial summary with revenue, expenses, invoices, payments
        """
        try:
            date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            date_to = datetime.now().strftime('%Y-%m-%d')
            
            # Get invoices in period
            invoices = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'search_read',
                [[
                    ['move_type', 'in', ['out_invoice', 'out_refund']],
                    ['invoice_date', '>=', date_from],
                    ['invoice_date', '<=', date_to],
                    ['state', '!=', 'draft']
                ]],
                {'fields': ['id', 'name', 'partner_id', 'amount_total', 'amount_residual', 'state', 'invoice_date']}
            )
            
            # Get bills (expenses) in period
            bills = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'search_read',
                [[
                    ['move_type', 'in', ['in_invoice', 'in_refund']],
                    ['invoice_date', '>=', date_from],
                    ['invoice_date', '<=', date_to],
                    ['state', '!=', 'draft']
                ]],
                {'fields': ['id', 'name', 'partner_id', 'amount_total', 'state', 'invoice_date']}
            )
            
            # Get payments in period
            payments = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.payment', 'search_read',
                [[
                    ['date', '>=', date_from],
                    ['date', '<=', date_to],
                    ['state', '=', 'posted']
                ]],
                {'fields': ['id', 'name', 'amount', 'partner_id', 'date', 'payment_type']}
            )
            
            # Calculate totals
            total_revenue = sum(inv['amount_total'] for inv in invoices if inv['move_type'] == 'out_invoice')
            total_refunds = sum(inv['amount_total'] for inv in invoices if inv['move_type'] == 'out_refund')
            total_expenses = sum(bill['amount_total'] for bill in bills if bill['move_type'] == 'in_invoice')
            total_received = sum(pay['amount'] for pay in payments if pay['payment_type'] == 'inbound')
            total_paid = sum(pay['amount'] for pay in payments if pay['payment_type'] == 'outbound')
            
            # Outstanding receivables
            total_receivable = sum(inv['amount_residual'] for inv in invoices if inv['move_type'] == 'out_invoice')
            
            return {
                'success': True,
                'period': {
                    'from': date_from,
                    'to': date_to,
                    'days': days
                },
                'revenue': {
                    'total': total_revenue,
                    'refunds': total_refunds,
                    'net': total_revenue - total_refunds
                },
                'expenses': {
                    'total': total_expenses
                },
                'payments': {
                    'received': total_received,
                    'paid': total_paid
                },
                'receivables': {
                    'outstanding': total_receivable
                },
                'summary': {
                    'invoices_count': len(invoices),
                    'bills_count': len(bills),
                    'payments_count': len(payments),
                    'net_profit': (total_revenue - total_refunds) - total_expenses
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting financial summary: {e}")
            return {'success': False, 'error': str(e)}

    def get_outstanding_invoices(self) -> List[Dict]:
        """Get list of unpaid invoices."""
        try:
            invoices = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'search_read',
                [[
                    ['move_type', '=', 'out_invoice'],
                    ['state', '=', 'posted'],
                    ['payment_state', '!=', 'paid'],
                    ['amount_residual', '>', 0]
                ]],
                {'fields': ['id', 'name', 'partner_id', 'amount_total', 'amount_residual', 'invoice_date', 'invoice_date_due']}
            )
            
            return invoices
            
        except Exception as e:
            logger.error(f"Error getting outstanding invoices: {e}")
            return []

    def create_journal_entry(self, name: str, line_ids: List[Dict], 
                             date: str = None) -> Dict[str, Any]:
        """
        Create a manual journal entry.
        
        Args:
            name: Entry reference
            line_ids: List of line items with account, debit, credit, partner_id
            date: Entry date
            
        Returns:
            Journal entry ID
        """
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
            
            # Prepare journal entry lines
            lines = []
            for line in line_ids:
                lines.append((0, 0, {
                    'account_id': line.get('account_id'),
                    'debit': line.get('debit', 0),
                    'credit': line.get('credit', 0),
                    'partner_id': line.get('partner_id'),
                    'name': line.get('name', name)
                }))
            
            entry_data = {
                'journal_id': 1,  # Miscellaneous Operations
                'date': date,
                'ref': name,
                'line_ids': lines
            }
            
            entry_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'create', [entry_data]
            )
            
            # Post entry
            self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'action_post', [[entry_id]]
            )
            
            logger.info(f"Created journal entry: {entry_id}")
            
            return {
                'success': True,
                'entry_id': entry_id,
                'name': name
            }
            
        except Exception as e:
            logger.error(f"Error creating journal entry: {e}")
            return {'success': False, 'error': str(e)}


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Odoo MCP Server - Gold Tier")
        print()
        print("Usage: python odoo_mcp_server.py <command> [options]")
        print()
        print("Commands:")
        print("  create_invoice --partner <name> --email <email> --amount <amount> --description <desc>")
        print("  log_payment --invoice_id <id> --amount <amount> --reference <ref>")
        print("  get_summary [--days 30]")
        print("  create_partner --name <name> --email <email>")
        print("  get_outstanding")
        print()
        print("Environment Variables (or set in .env):")
        print("  ODOO_URL=http://localhost:8069")
        print("  ODOO_DB=odoo_db")
        print("  ODOO_USERNAME=admin")
        print("  ODOO_PASSWORD=admin")
        sys.exit(1)

    command = sys.argv[1]

    # Parse keyword arguments
    kwargs = {}
    for i in range(2, len(sys.argv), 2):
        if i + 1 < len(sys.argv):
            key = sys.argv[i].replace('--', '')
            value = sys.argv[i + 1]
            # Try to convert to number
            try:
                if '.' in value:
                    kwargs[key] = float(value)
                else:
                    kwargs[key] = int(value)
            except ValueError:
                kwargs[key] = value

    try:
        server = OdooMCPServer()

        if command == 'create_invoice':
            result = server.create_invoice(**kwargs)
        elif command == 'log_payment':
            result = server.log_payment(**kwargs)
        elif command == 'get_summary':
            days = kwargs.get('days', 30)
            result = server.get_financial_summary(days=days)
        elif command == 'create_partner':
            result = server.create_partner(**kwargs)
        elif command == 'get_outstanding':
            result = server.get_outstanding_invoices()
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
        logger.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
