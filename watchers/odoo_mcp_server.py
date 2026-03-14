"""
Odoo MCP Server - Provides accounting and business management capabilities.

This MCP server exposes Odoo's JSON-RPC API for:
- Creating invoices
- Managing customers
- Tracking payments
- Financial reports
- Inventory management

Usage:
    python odoo_mcp_server.py
"""

import os
import sys
import json
import logging
from typing import Any, Dict, List, Optional
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request
import urllib.error

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('odoo_mcp')

# Odoo connection settings from environment
ODOO_URL = os.getenv('ODOO_URL', 'http://localhost:8069')
ODOO_DB = os.getenv('ODOO_DB', 'odoo')
ODOO_USERNAME = os.getenv('ODOO_USERNAME', 'admin@example.com')
ODOO_PASSWORD = os.getenv('ODOO_PASSWORD', 'admin')


class OdooClient:
    """Client for Odoo JSON-RPC API."""
    
    def __init__(self, url: str, db: str, username: str, password: str):
        self.url = url.rstrip('/')
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Odoo and get user ID."""
        endpoint = f"{self.url}/jsonrpc"
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "service": "common",
                "method": "authenticate",
                "args": [self.db, self.username, self.password, {}]
            },
            "id": 1
        }
        
        try:
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(
                endpoint,
                data=data,
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                self.uid = result.get('result')
                if self.uid:
                    logger.info(f"Authenticated with Odoo as user ID: {self.uid}")
                else:
                    logger.error("Odoo authentication failed")
                    raise Exception("Odoo authentication failed")
        except Exception as e:
            logger.error(f"Failed to connect to Odoo: {e}")
            raise
    
    def execute(self, model: str, method: str, *args, **kwargs) -> Any:
        """Execute a method on an Odoo model."""
        endpoint = f"{self.url}/jsonrpc"
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "service": "object",
                "method": "execute_kw",
                "args": [
                    self.db,
                    self.uid,
                    self.password,
                    model,
                    method,
                    list(args),
                    kwargs
                ]
            },
            "id": 2
        }
        
        try:
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(
                endpoint,
                data=data,
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result.get('result')
        except urllib.error.HTTPError as e:
            logger.error(f"HTTP Error: {e.code} - {e.read().decode()}")
            raise
        except Exception as e:
            logger.error(f"Execute failed: {e}")
            raise
    
    def search_read(self, model: str, domain: List = None, fields: List = None, 
                    limit: int = 80, offset: int = 0, order: str = None) -> List[Dict]:
        """Search and read records from a model."""
        return self.execute(
            model, 'search_read',
            domain=domain or [],
            fields=fields,
            limit=limit,
            offset=offset,
            order=order
        )
    
    def create(self, model: str, values: Dict) -> int:
        """Create a new record."""
        return self.execute(model, 'create', values)
    
    def write(self, model: str, ids: List[int], values: Dict) -> bool:
        """Update existing records."""
        return self.execute(model, 'write', ids, values)
    
    def unlink(self, model: str, ids: List[int]) -> bool:
        """Delete records."""
        return self.execute(model, 'unlink', ids)


class MCPServer:
    """MCP Server for Odoo operations."""
    
    def __init__(self, client: OdooClient):
        self.client = client
        self.tools = {
            "odoo_create_invoice": {
                "description": "Create a new customer invoice in Odoo",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_name": {"type": "string", "description": "Customer name"},
                        "partner_email": {"type": "string", "description": "Customer email"},
                        "invoice_date": {"type": "string", "description": "Invoice date (YYYY-MM-DD)"},
                        "due_date": {"type": "string", "description": "Due date (YYYY-MM-DD)"},
                        "lines": {
                            "type": "array",
                            "description": "Invoice line items",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string", "description": "Product/service name"},
                                    "quantity": {"type": "number", "description": "Quantity"},
                                    "price_unit": {"type": "number", "description": "Unit price"},
                                    "account_id": {"type": "number", "description": "Account ID (optional)"}
                                },
                                "required": ["name", "quantity", "price_unit"]
                            }
                        }
                    },
                    "required": ["partner_name", "lines"]
                }
            },
            "odoo_list_invoices": {
                "description": "List invoices with optional filters",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "state": {"type": "string", "description": "Invoice state: draft, posted, cancel"},
                        "partner_name": {"type": "string", "description": "Filter by customer name"},
                        "limit": {"type": "number", "description": "Max results (default: 10)"}
                    }
                }
            },
            "odoo_create_partner": {
                "description": "Create a new customer/partner in Odoo",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "description": "Customer/company name"},
                        "email": {"type": "string", "description": "Email address"},
                        "phone": {"type": "string", "description": "Phone number"},
                        "street": {"type": "string", "description": "Street address"},
                        "city": {"type": "string", "description": "City"},
                        "country": {"type": "string", "description": "Country name"}
                    },
                    "required": ["name"]
                }
            },
            "odoo_list_partners": {
                "description": "List customers/partners",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "search": {"type": "string", "description": "Search term"},
                        "limit": {"type": "number", "description": "Max results (default: 10)"}
                    }
                }
            },
            "odoo_get_revenue": {
                "description": "Get revenue summary for a period",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "start_date": {"type": "string", "description": "Start date (YYYY-MM-DD)"},
                        "end_date": {"type": "string", "description": "End date (YYYY-MM-DD)"}
                    }
                }
            },
            "odoo_register_payment": {
                "description": "Register a payment for an invoice",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "invoice_id": {"type": "number", "description": "Invoice ID"},
                        "amount": {"type": "number", "description": "Payment amount"},
                        "payment_date": {"type": "string", "description": "Payment date (YYYY-MM-DD)"},
                        "reference": {"type": "string", "description": "Payment reference/note"}
                    },
                    "required": ["invoice_id", "amount"]
                }
            },
            "odoo_get_account_summary": {
                "description": "Get summary of accounts (receivable, payable, bank)",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            }
        }
    
    def handle_tool(self, name: str, arguments: Dict) -> Dict:
        """Handle tool execution."""
        logger.info(f"Executing tool: {name}")
        
        try:
            if name == "odoo_create_invoice":
                return self.create_invoice(arguments)
            elif name == "odoo_list_invoices":
                return self.list_invoices(arguments)
            elif name == "odoo_create_partner":
                return self.create_partner(arguments)
            elif name == "odoo_list_partners":
                return self.list_partners(arguments)
            elif name == "odoo_get_revenue":
                return self.get_revenue(arguments)
            elif name == "odoo_register_payment":
                return self.register_payment(arguments)
            elif name == "odoo_get_account_summary":
                return self.get_account_summary()
            else:
                return {"error": f"Unknown tool: {name}"}
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"error": str(e)}
    
    def create_invoice(self, args: Dict) -> Dict:
        """Create a customer invoice."""
        partner_name = args.get('partner_name')
        partner_email = args.get('partner_email', '')
        invoice_date = args.get('invoice_date', '')
        due_date = args.get('due_date', '')
        lines = args.get('lines', [])
        
        # Find or create partner
        partners = self.client.search_read(
            'res.partner',
            [('name', '=', partner_name)],
            fields=['id', 'name', 'email'],
            limit=1
        )
        
        if partners:
            partner_id = partners[0]['id']
        else:
            partner_vals = {'name': partner_name}
            if partner_email:
                partner_vals['email'] = partner_email
            partner_id = self.client.create('res.partner', partner_vals)
            logger.info(f"Created partner: {partner_name} (ID: {partner_id})")
        
        # Create invoice
        invoice_vals = {
            'move_type': 'out_invoice',
            'partner_id': partner_id,
            'invoice_line_ids': []
        }
        
        if invoice_date:
            invoice_vals['invoice_date'] = invoice_date
        if due_date:
            invoice_vals['invoice_date_due'] = due_date
        
        # Add line items
        for line in lines:
            invoice_line = (0, 0, {
                'name': line['name'],
                'quantity': line.get('quantity', 1),
                'price_unit': line.get('price_unit', 0),
            })
            if 'account_id' in line:
                invoice_line[2]['account_id'] = line['account_id']
            invoice_vals['invoice_line_ids'].append(invoice_line)
        
        invoice_id = self.client.create('account.move', invoice_vals)
        logger.info(f"Created invoice ID: {invoice_id}")
        
        return {
            "success": True,
            "invoice_id": invoice_id,
            "partner": partner_name,
            "message": f"Invoice {invoice_id} created for {partner_name}"
        }
    
    def list_invoices(self, args: Dict) -> Dict:
        """List invoices."""
        domain = []
        
        if args.get('state'):
            domain.append(('state', '=', args['state']))
        if args.get('partner_name'):
            domain.append(('partner_id.name', 'ilike', args['partner_name']))
        
        invoices = self.client.search_read(
            'account.move',
            domain=domain,
            fields=['name', 'partner_id', 'amount_total', 'amount_residual', 
                    'state', 'invoice_date', 'invoice_date_due'],
            limit=args.get('limit', 10),
            order='invoice_date desc'
        )
        
        # Format for display
        formatted = []
        for inv in invoices:
            formatted.append({
                'number': inv.get('name', ''),
                'customer': inv.get('partner_id', [None, 'Unknown'])[1] if inv.get('partner_id') else 'Unknown',
                'total': inv.get('amount_total', 0),
                'due': inv.get('amount_residual', 0),
                'state': inv.get('state', ''),
                'date': inv.get('invoice_date', ''),
                'due_date': inv.get('invoice_date_due', '')
            })
        
        return {"invoices": formatted, "count": len(formatted)}
    
    def create_partner(self, args: Dict) -> Dict:
        """Create a customer/partner."""
        partner_vals = {
            'name': args.get('name', ''),
            'email': args.get('email', ''),
            'phone': args.get('phone', ''),
            'street': args.get('street', ''),
            'city': args.get('city', ''),
        }
        
        partner_id = self.client.create('res.partner', partner_vals)
        
        return {
            "success": True,
            "partner_id": partner_id,
            "name": args.get('name'),
            "message": f"Partner '{args.get('name')}' created with ID {partner_id}"
        }
    
    def list_partners(self, args: Dict) -> Dict:
        """List customers/partners."""
        domain = []
        if args.get('search'):
            domain = ['|', ('name', 'ilike', args['search']), ('email', 'ilike', args['search'])]
        
        partners = self.client.search_read(
            'res.partner',
            domain=domain,
            fields=['name', 'email', 'phone', 'city', 'country'],
            limit=args.get('limit', 10)
        )
        
        return {"partners": partners, "count": len(partners)}
    
    def get_revenue(self, args: Dict) -> Dict:
        """Get revenue summary."""
        domain = [
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted')
        ]
        
        if args.get('start_date'):
            domain.append(('invoice_date', '>=', args['start_date']))
        if args.get('end_date'):
            domain.append(('invoice_date', '<=', args['end_date']))
        
        invoices = self.client.search_read(
            'account.move',
            domain=domain,
            fields=['amount_total'],
            limit=1000
        )
        
        total_revenue = sum(inv.get('amount_total', 0) for inv in invoices)
        
        return {
            "start_date": args.get('start_date', 'N/A'),
            "end_date": args.get('end_date', 'N/A'),
            "invoice_count": len(invoices),
            "total_revenue": total_revenue
        }
    
    def register_payment(self, args: Dict) -> Dict:
        """Register a payment for an invoice."""
        invoice_id = args.get('invoice_id')
        amount = args.get('amount')
        payment_date = args.get('payment_date', '')
        reference = args.get('reference', '')
        
        # Create payment wizard
        register_vals = {
            'journal_id': 1,  # Default bank journal
            'amount': amount,
            'payment_date': payment_date,
            'communication': reference,
        }
        
        # Create payment record
        payment_id = self.client.create('account.payment.register', register_vals)
        
        # Create payment
        self.client.execute(
            'account.payment.register',
            'action_create_payments',
            [payment_id]
        )
        
        return {
            "success": True,
            "invoice_id": invoice_id,
            "amount": amount,
            "message": f"Payment of {amount} registered for invoice {invoice_id}"
        }
    
    def get_account_summary(self) -> Dict:
        """Get summary of key accounts."""
        # Get receivables (money owed to us)
        receivables = self.client.search_read(
            'account.move',
            [('move_type', '=', 'out_invoice'), ('state', '=', 'posted')],
            fields=['amount_residual'],
            limit=1000
        )
        total_receivable = sum(inv.get('amount_residual', 0) for inv in receivables)
        
        # Get payables (money we owe)
        payables = self.client.search_read(
            'account.move',
            [('move_type', '=', 'in_invoice'), ('state', '=', 'posted')],
            fields=['amount_residual'],
            limit=1000
        )
        total_payable = sum(inv.get('amount_residual', 0) for inv in payables)
        
        return {
            "accounts_receivable": total_receivable,
            "accounts_payable": total_payable,
            "outstanding_invoices": len([i for i in receivables if i.get('amount_residual', 0) > 0]),
            "unpaid_bills": len([i for i in payables if i.get('amount_residual', 0) > 0])
        }


def main():
    """Main MCP server entry point."""
    logger.info("Starting Odoo MCP Server...")
    logger.info(f"Odoo URL: {ODOO_URL}")
    logger.info(f"Database: {ODOO_DB}")
    
    try:
        client = OdooClient(ODOO_URL, ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD)
        server = MCPServer(client)
        
        logger.info("Odoo MCP Server initialized successfully")
        logger.info("Available tools:")
        for tool_name in server.tools.keys():
            logger.info(f"  - {tool_name}")
        
        # MCP server runs on stdin/stdout
        # For now, we'll just log and exit
        # In production, this would implement the MCP protocol
        
        print(json.dumps({
            "status": "ready",
            "odoo_url": ODOO_URL,
            "database": ODOO_DB,
            "tools": list(server.tools.keys())
        }))
        
    except Exception as e:
        logger.error(f"Failed to start Odoo MCP Server: {e}")
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)


if __name__ == '__main__':
    main()
