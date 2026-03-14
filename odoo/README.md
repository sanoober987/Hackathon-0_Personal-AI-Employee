# Odoo 19 Setup Guide

**Purpose:** Local Odoo Community instance for accounting and business management.

---

## Quick Start

### 1. Start Odoo

```bash
cd odoo
docker-compose up -d
```

### 2. Wait for Initialization (2-3 minutes)

```bash
# Check logs
docker-compose logs -f odoo

# Wait for: "Odoo is ready" message
```

### 3. Access Odoo

Open: http://localhost:8069

**Default Credentials:**
- **Database:** Create new database
- **Master Password:** `admin_secret_2026`
- **Email:** `admin@example.com`
- **Password:** `admin`

### 4. Install Accounting Module

1. Go to **Apps**
2. Search for "Accounting"
3. Click **Install** on "Invoicing" (free) or "Accounting" (full)

---

## Odoo Configuration

### Database Connection

| Parameter | Value |
|-----------|-------|
| Host | localhost |
| Port | 8069 |
| Database | Your database name |
| Username | Your admin email |
| Password | Your admin password |

### JSON-RPC API Endpoint

```
http://localhost:8069/jsonrpc
```

---

## Common Operations

### Start Odoo

```bash
docker-compose up -d
```

### Stop Odoo

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f odoo
```

### Restart Odoo

```bash
docker-compose restart
```

### Reset Odoo (WARNING: Deletes all data)

```bash
docker-compose down -v
docker-compose up -d
```

---

## MCP Server Configuration

Add to `mcp-config.json`:

```json
{
  "mcpServers": {
    "odoo": {
      "command": "python",
      "args": [
        "watchers/odoo_mcp_server.py"
      ],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "your_database",
        "ODOO_USERNAME": "admin@example.com",
        "ODOO_PASSWORD": "your_password"
      }
    }
  }
}
```

---

## Testing Connection

```bash
python watchers/test_odoo_connection.py
```

---

## File Structure

```
odoo/
├── docker-compose.yml      # Docker configuration
├── config/
│   └── odoo.conf          # Odoo server config
├── addons/                 # Custom modules (optional)
└── README.md              # This file
```

---

## Security Notes

**Change these passwords in production:**
- `admin_secret_2026` (master password)
- `odoo_secret_password_2026` (database password)

**For production deployment:**
1. Use HTTPS reverse proxy (nginx/traefik)
2. Set strong passwords
3. Enable Odoo security settings
4. Regular backups

---

## Backup Odoo Data

### Database Backup

```bash
docker exec ai_employee_odoo_db pg_dump -U odoo -F c -f /tmp/backup.dump postgres
docker cp ai_employee_odoo_db:/tmp/backup.dump ./odoo_backup.dump
```

### Restore Database

```bash
docker cp ./odoo_backup.dump ai_employee_odoo_db:/tmp/backup.dump
docker exec ai_employee_odoo_db pg_restore -U odoo -d postgres -c /tmp/backup.dump
```

---

## Troubleshooting

### Odoo Won't Start

```bash
# Check logs
docker-compose logs odoo

# Check PostgreSQL
docker-compose logs postgres

# Restart
docker-compose restart
```

### Port Already in Use

Change port in `docker-compose.yml`:
```yaml
ports:
  - "8070:8069"  # Use 8070 instead of 8069
```

### Database Connection Error

```bash
# Check PostgreSQL is running
docker-compose ps

# Restart PostgreSQL
docker-compose restart postgres
```

---

## Resources

- [Odoo Documentation](https://www.odoo.com/documentation/)
- [Odoo 19 Release Notes](https://www.odoo.com/documentation/19.0/)
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/backend/jsonrpc.html)

---

*Last Updated: 2026-03-11*
