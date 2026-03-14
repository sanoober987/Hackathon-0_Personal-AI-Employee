---
name: email-mcp
description: |
  Model Context Protocol (MCP) server for sending emails via Gmail.
  Enables Qwen Code to send, draft, and search emails. Supports attachments,
  HTML content, and approval workflow for sensitive actions.
---

# Email MCP Server

Send and manage emails through Qwen Code with human-in-the-loop approval.

## Prerequisites

1. **Node.js** v24+ LTS
2. **Gmail API** credentials (same as Gmail Watcher)
3. **Qwen Code** with MCP support

## Setup

### 1. Install Email MCP

```bash
npm install -g @modelcontextprotocol/server-gmail
```

Or use local installation:

```bash
git clone https://github.com/modelcontextprotocol/servers.git
cd servers/src/gmail
npm install
```

### 2. Configure Credentials

Create `~/.config/qwen-code/gmail-credentials.json`:

```json
{
  "clientId": "your-client-id.apps.googleusercontent.com",
  "clientSecret": "your-client-secret",
  "refreshToken": "your-refresh-token",
  "scopes": ["https://www.googleapis.com/auth/gmail.send"]
}
```

### 3. Configure Qwen Code MCP

Edit `~/.config/qwen-code/mcp.json`:

```json
{
  "servers": {
    "email": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-gmail"],
      "env": {
        "GMAIL_CLIENT_ID": "your-client-id",
        "GMAIL_CLIENT_SECRET": "your-client-secret",
        "GMAIL_REFRESH_TOKEN": "your-refresh-token"
      }
    }
  }
}
```

## Available Tools

### send_email

Send an email immediately.

```bash
qwen "Use email MCP to send an email to john@example.com with subject 'Meeting Confirmation'"
```

**Parameters:**
- `to`: Recipient email address
- `subject`: Email subject
- `body`: Email content (supports HTML)
- `cc`: Optional CC recipients
- `bcc`: Optional BCC recipients
- `attachments`: Optional file paths

### draft_email

Create a draft email for review.

```bash
qwen "Draft an email to client@example.com about the project update"
```

### search_emails

Search Gmail for specific emails.

```bash
qwen "Search for emails from john@example.com this week"
```

**Parameters:**
- `query`: Gmail search query
- `maxResults`: Number of results (default: 10)

### list_labels

List Gmail labels/categories.

### modify_labels

Add or remove labels from emails.

## Usage Examples

### Send Simple Email

```bash
qwen "Send email to team@company.com:
Subject: Daily Standup Update
Body: Hi team, today I worked on the AI Employee project. Best, Qwen"
```

### Send Email with Attachment

```bash
qwen "Send email to client@example.com with the invoice PDF attached from ./Accounting/invoice_001.pdf"
```

### Draft for Approval

```bash
qwen "Draft an email to vendor@supplier.com requesting a quote for 100 units"
```

### Search and Reply

```bash
qwen "Find the latest email from boss@company.com and draft a reply"
```

## Approval Workflow

For sensitive actions, use the approval pattern:

### 1. Create Approval Request

Qwen creates: `/Pending_Approval/EMAIL_Send_Quote.md`

```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Project Quote
created: 2026-03-09T15:00:00
status: pending
---

## Email Details

**To:** client@example.com
**Subject:** Project Quote
**Body:**
Dear Client,

Please find attached the quote for the project...

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

### 2. User Approval

- **Approve:** Move file to `/Approved/`
- **Reject:** Move file to `/Rejected/`

### 3. Execute Action

```bash
qwen "Check /Approved folder and send any pending emails"
```

## Integration with Watchers

When Gmail Watcher detects an email requiring reply:

1. **Watcher** creates action file in `/Needs_Action/`
2. **Qwen** reads and drafts reply
3. **Qwen** creates approval request (if needed)
4. **User** approves by moving file
5. **Qwen** sends via Email MCP
6. **Qwen** logs action and moves to `/Done/`

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failed | Refresh tokens expired, re-authenticate |
| MCP server not found | Run `npm install -g @modelcontextprotocol/server-gmail` |
| Email not sending | Check Gmail API quotas and permissions |
| Connection timeout | Verify MCP server is running |

## Security Best Practices

1. **Never store** credentials in vault
2. **Use approval workflow** for all external emails
3. **Review drafts** before sending
4. **Log all sent emails** in Dashboard.md
5. **Rotate credentials** every 90 days

## Testing Connection

```bash
# Test MCP server
qwen "List Gmail labels using email MCP"

# Send test email to self
qwen "Send a test email to my own address using email MCP"
```

## Example Session

```bash
# Start processing
qwen "Check /Needs_Action for emails requiring replies"

# Qwen drafts replies
qwen "I've drafted 3 email replies in /Pending_Approval/"

# User approves (moves files manually)

# Send approved emails
qwen "Send all approved emails from /Approved/ folder"

# Update dashboard
qwen "Update Dashboard.md with sent email count"
```
