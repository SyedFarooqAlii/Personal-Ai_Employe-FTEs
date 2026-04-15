# Odoo MCP Server - Gold Tier

Model Context Protocol server for Odoo Community integration.
Provides accounting, invoicing, and business management capabilities.

## Features

- Create and manage invoices
- Track payments and receipts
- Generate financial reports
- Manage customers and vendors
- Log accounting transactions

## Setup

### 1. Start Odoo with Docker

```bash
cd odoo
docker-compose up -d
```

Wait 2-3 minutes for Odoo to start, then access at: http://localhost:8069

### 2. Install Odoo Python Client

```bash
pip install xmlrpc-client requests
```

### 3. Configure Odoo

1. Open http://localhost:8069
2. Create database (e.g., "odoo_db")
3. Set up admin user
4. Install Accounting app

## Usage

### Send Invoice

```bash
python odoo_mcp_server.py create_invoice \
  --partner "Client Name" \
  --email "client@example.com" \
  --amount 1000.00 \
  --description "Consulting Services"
```

### Log Payment

```bash
python odoo_mcp_server.py log_payment \
  --invoice_id 123 \
  --amount 1000.00 \
  --reference "Payment received"
```

### Get Financial Summary

```bash
python odoo_mcp_server.py get_summary
```
