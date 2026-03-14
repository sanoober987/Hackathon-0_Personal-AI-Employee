---
name: approval-workflow
description: |
  Human-in-the-Loop (HITL) approval workflow for sensitive actions.
  Manages approval requests in /Pending_Approval, /Approved, and /Rejected
  folders. Supports payments, emails, social media posts, and other
  sensitive actions requiring human authorization.
---

# Approval Workflow

Human-in-the-Loop pattern for sensitive AI Employee actions.

## Overview

The approval workflow ensures that sensitive actions require explicit human authorization before execution. This protects against:

- Unauthorized payments
- Inappropriate email replies
- Incorrect social media posts
- System configuration changes

## Folder Structure

```
AI_Employee_Vault/
├── Pending_Approval/    # Awaiting human decision
├── Approved/            # Authorized actions ready to execute
├── Rejected/            # Denied actions (logged for audit)
└── Done/                # Completed actions with approval
```

## Approval Request Format

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
reason: Invoice #1234 payment
created: 2026-03-09T10:30:00
expires: 2026-03-10T10:30:00
status: pending
priority: normal
---

# Payment Approval Request

## Details

| Field | Value |
|-------|-------|
| **Action** | Payment |
| **Amount** | $500.00 |
| **Recipient** | Client A |
| **Bank** | XXXX1234 |
| **Reference** | Invoice #1234 |
| **Due Date** | 2026-03-15 |

## Justification

Payment for Invoice #1234 dated 2026-03-01. Services rendered as per contract.

## Risk Assessment

- ✅ Vendor verified
- ✅ Invoice matches purchase order
- ✅ Within budget
- ⚠️ Requires manual bank login

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder and add reason.

---
*Created by AI Employee - Requires Human Approval*
```

## Action Types

### Payment Actions

**Threshold Rules:**

| Amount | Action |
|--------|--------|
| < $100 | Auto-approve if invoice verified |
| $100 - $500 | Flag for review |
| > $500 | **Always** require explicit approval |

**File Location:** `/Pending_Approval/PAYMENT_<recipient>_<date>.md`

### Email Actions

**When to Require Approval:**

- First-time recipient
- Sensitive topics (legal, financial, HR)
- Bulk emails (>10 recipients)
- External communications

**File Location:** `/Pending_Approval/EMAIL_<subject>_<date>.md`

### Social Media Actions

**Always Require Approval:**

- All public posts
- Responses to comments
- Direct messages to clients

**File Location:** `/Pending_Approval/SOCIAL_<platform>_<date>.md`

### System Actions

**Require Approval:**

- Installing new software
- Changing configurations
- Accessing sensitive data

**File Location:** `/Pending_Approval/SYSTEM_<action>_<date>.md`

## Workflow Steps

### Step 1: Create Approval Request

Qwen Code creates the request:

```bash
qwen "Create approval request for payment of $500 to Client A for Invoice #1234"
```

This creates: `/Pending_Approval/PAYMENT_Client_A_2026-03-09.md`

### Step 2: Human Review

User reviews the request in Obsidian:

1. Open `/Pending_Approval/` folder
2. Read the request details
3. Verify information
4. Make decision

### Step 3: Decision

**To Approve:**
```bash
# Move file in Obsidian or file explorer
move Pending_Approval/PAYMENT_Client_A_2026-03-09.md Approved/
```

**To Reject:**
```bash
# Move file and add rejection reason
move Pending_Approval/PAYMENT_Client_A_2026-03-09.md Rejected/
```

Add to the rejected file:
```markdown
## Rejection Reason
Budget not approved for this quarter. Resubmit in Q2.
- Manager, 2026-03-09
```

### Step 4: Execute Approved Action

```bash
qwen "Check /Approved folder and execute pending actions"
```

Qwen will:
1. Read all files in `/Approved/`
2. Execute each action using appropriate MCP server
3. Log results
4. Move completed files to `/Done/`

### Step 5: Audit Logging

After execution, Qwen updates:

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
status: completed
completed: 2026-03-09T15:30:00
---

# Payment - COMPLETED

## Execution Log

- **Approved:** 2026-03-09 14:00 by User
- **Executed:** 2026-03-09 15:30 by Qwen
- **Transaction ID:** TXN123456
- **Confirmation:** Payment successful

## Moved to Done
2026-03-09 15:30
```

## Configuration

Create `watchers/approval_config.json`:

```json
{
  "thresholds": {
    "payment_auto_approve": 100,
    "payment_require_approval": 500,
    "email_require_approval": true,
    "social_always_require_approval": true
  },
  "expiration": {
    "enabled": true,
    "hours": 24,
    "action": "notify"
  },
  "notifications": {
    "enabled": true,
    "channel": "whatsapp",
    "message": "Approval required: {action} for {amount}"
  }
}
```

## Auto-Approval Rules

Some actions can be auto-approved:

```bash
qwen "Create auto-approval rules in Company_Handbook.md"
```

**Example Auto-Approval:**

```markdown
## Auto-Approved Actions

- Moving processed files to /Done
- Creating summary reports
- Categorizing transactions
- Drafting responses (not sending)
- Payments < $100 with verified invoice
```

## Escalation Rules

**Escalate Immediately If:**

- Payment > $500 detected
- Urgent deadline approaching
- Repeated approval requests (3+)
- Unusual pattern detected

**Escalation Method:**

1. Create urgent file with `priority: critical`
2. Update Dashboard with alert
3. Send WhatsApp notification (if configured)

## Monitoring Pending Approvals

```bash
# Check pending approvals
qwen "List all pending approval requests and their age"

# Check expired approvals
qwen "Find approval requests older than 24 hours"

# Summary for Dashboard
qwen "Create approval summary for Dashboard.md"
```

## Dashboard Integration

Update Dashboard.md with approval status:

```markdown
## Approval Status

| Status | Count | Oldest |
|--------|-------|--------|
| Pending | 3 | 2 hours |
| Approved (pending exec) | 1 | 30 min |
| Rejected (today) | 0 | - |
| Completed (today) | 5 | - |
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| File not moving | Check file isn't open in another program |
| Action not executing | Verify MCP server is connected |
| Duplicate approvals | Check file naming includes timestamp |
| Expired approvals | Set up notification reminders |

## Best Practices

1. **Clear descriptions** - Include all relevant details
2. **Set expiration** - Don't leave approvals pending indefinitely
3. **Log everything** - Track who approved what and when
4. **Review rejections** - Learn from rejected requests
5. **Regular cleanup** - Archive old approvals monthly

## Example Session

```bash
# Qwen creates approval request
qwen "Create approval request for sending weekly newsletter to 50 subscribers"

# User reviews in Obsidian, moves to Approved/

# Qwen executes
qwen "Check /Approved and send the newsletter"

# Qwen logs and completes
qwen "Newsletter sent to 50 subscribers. Moved to /Done/"
```
