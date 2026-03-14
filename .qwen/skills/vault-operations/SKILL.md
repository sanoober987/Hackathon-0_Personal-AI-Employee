---
name: vault-operations
description: |
  Obsidian vault management for AI Employee. Read, write, and organize
  markdown files in the vault. Process tasks from /Needs_Action, update
  Dashboard.md, and move completed items to /Done. Use for all vault
  operations including task processing, file organization, and status updates.
---

# Vault Operations

Manage the AI Employee's Obsidian vault - the central memory and dashboard system.

## Vault Structure

```
AI_Employee_Vault/
├── Dashboard.md           # Main status dashboard
├── Company_Handbook.md    # Rules of engagement
├── Business_Goals.md      # Objectives and metrics
├── Inbox/                 # Raw incoming items
├── Needs_Action/          # Items requiring processing
├── Done/                  # Completed tasks
├── Plans/                 # Generated plans
├── Pending_Approval/      # Awaiting human approval
├── Approved/              # Approved actions
├── Rejected/              # Rejected actions
├── Accounting/            # Financial records
└── Briefings/             # CEO briefings
```

## Quick Reference

### Read Vault Files

```bash
# Read Dashboard
claude read AI_Employee_Vault/Dashboard.md

# Read all pending items
claude read AI_Employee_Vault/Needs_Action/*.md

# Read Company Handbook for rules
claude read AI_Employee_Vault/Company_Handbook.md
```

### Write/Update Files

```bash
# Update Dashboard status
claude "Update Dashboard.md with current task counts from Needs_Action folder"

# Create new action file
claude "Create a new task file in Needs_Action for: [task description]"

# Write completion summary
claude "Write summary of completed work to Done/[task-name].md"
```

### Process Tasks

```bash
# Process all pending items
claude "Check /Needs_Action folder, process each item according to Company_Handbook rules, move completed to /Done"

# Create action plan
claude "Review all pending tasks and create a Plan.md with prioritized steps"

# Update business metrics
claude "Read Business_Goals.md and update progress based on completed tasks"
```

## Workflow: Task Processing

1. **Read** all files in `/Needs_Action/`
2. **Check** `Company_Handbook.md` for applicable rules
3. **Process** each item according to priority and type
4. **Update** `Dashboard.md` with status changes
5. **Move** completed items to `/Done/`
6. **Log** actions in activity section

## Workflow: Human-in-the-Loop

For actions requiring approval:

1. Create file in `/Pending_Approval/`:
   ```markdown
   ---
   type: approval_request
   action: [action_type]
   created: [timestamp]
   status: pending
   ---
   
   ## Action Required
   [Description of action]
   
   ## To Approve
   Move this file to /Approved folder.
   
   ## To Reject
   Move this file to /Rejected folder.
   ```

2. Wait for user to move file
3. If moved to `/Approved/`: Execute action
4. If moved to `/Rejected/`: Log and skip

## Workflow: Dashboard Update

Update `Dashboard.md` with current status:

```bash
claude "Update Dashboard.md:
- Count files in /Needs_Action
- Count files in /Pending_Approval  
- List today's completed tasks from /Done
- Update financial snapshot from /Accounting
- Refresh activity log"
```

## File Movement Commands

```bash
# Move completed task to Done
move AI_Employee_Vault/Needs_Action/TASK_001.md AI_Employee_Vault/Done/

# Move approval request
move AI_Employee_Vault/Pending_Approval/PAYMENT_001.md AI_Employee_Vault/Approved/

# Archive old completed tasks
move AI_Employee_Vault/Done/*.md AI_Employee_Vault/Archive/2026-03/
```

## Best Practices

1. **Always check Company_Handbook.md** before taking actions
2. **Update Dashboard.md** after significant changes
3. **Move files promptly** - don't leave items in Needs_Action after processing
4. **Log all actions** in the activity section
5. **Respect approval workflow** - never skip for sensitive actions
6. **Maintain file naming** - use consistent prefixes (EMAIL_, FILE_, TASK_, etc.)

## Error Handling

| Issue | Solution |
|-------|----------|
| File not found | Check folder path, verify file exists |
| Permission denied | Check file isn't open in another program |
| Duplicate file | Add timestamp or unique ID to filename |
| Dashboard out of sync | Re-read all folders and regenerate counts |

## Integration with Watchers

Watchers create files in `/Needs_Action/`. The vault-operations skill:
1. Detects new files (via watcher notification or periodic check)
2. Processes content according to type
3. Takes appropriate action
4. Updates Dashboard
5. Moves to `/Done/` when complete

## Example Session

```bash
# Start processing
claude "Process all items in AI_Employee_Vault/Needs_Action"

# Claude reads files, processes them, creates outputs
# Claude updates Dashboard.md
# Claude moves processed files to Done/

# Verify
claude "Show me what's left in Needs_Action and update the Dashboard"
```
