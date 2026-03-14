# AI Employee Task Scheduler Setup Guide

**Purpose:** Automate AI Employee watchers and briefings using Windows Task Scheduler.

**Tier:** Silver Tier Requirement ✓

---

## Quick Start

### 1. Open PowerShell as Administrator

- Press `Win + X` and select **Windows PowerShell (Admin)** or **Terminal (Admin)**
- Navigate to project root:
  ```powershell
  cd C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE
  ```

### 2. Run Setup Script

```powershell
.\scheduler\setup_tasks.ps1
```

**That's it!** All scheduled tasks are now registered.

---

## What Gets Installed

| Task Name | Trigger | Action |
|-----------|---------|--------|
| **Start_Watchers** | User logon (after 1 min delay) | Starts all watchers (Gmail, LinkedIn, File System) |
| **Stop_Watchers** | Daily at 11:00 PM | Gracefully stops all watchers |
| **Daily_Briefing** | Daily at 8:00 AM | Generates CEO Daily Briefing |
| **Weekly_Audit** | Sundays at 10:00 PM | Generates Weekly Business Audit |

---

## Scheduled Tasks Schedule

### Daily Operations

```
┌─────────────────────────────────────────────────────────┐
│  8:00 AM  →  Daily CEO Briefing Generated              │
│  11:00 PM →  Watchers Stopped (cleanup)                │
│  Logon    →  Watchers Started (after you login)        │
└─────────────────────────────────────────────────────────┘
```

### Weekly Operations

```
┌─────────────────────────────────────────────────────────┐
│  Sunday 10:00 PM  →  Weekly Business Audit             │
│                   →  Revenue analysis                  │
│                   →  Task completion review            │
│                   →  Bottleneck identification         │
│                   →  Subscription audit                │
└─────────────────────────────────────────────────────────┘
```

---

## Manual Operations

### View Scheduled Tasks

**Option 1: Task Scheduler GUI**
1. Press `Win + R`
2. Type `taskschd.msc` and press Enter
3. Navigate to: **Task Scheduler Library → AI_Employee**

**Option 2: Command Line**
```powershell
schtasks /Query /TN "AI_Employee" /FO LIST
```

### Run Tasks Manually

```powershell
# Start watchers
schtasks /Run /TN "AI_Employee\Start_Watchers"

# Stop watchers
schtasks /Run /TN "AI_Employee\Stop_Watchers"

# Generate daily briefing
schtasks /Run /TN "AI_Employee\Daily_Briefing"

# Generate weekly audit
schtasks /Run /TN "AI_Employee\Weekly_Audit"
```

### Check Task Status

```powershell
# View all AI Employee tasks
schtasks /Query /TN "AI_Employee" /FO TABLE

# View specific task
schtasks /Query /TN "AI_Employee\Daily_Briefing" /V /FO LIST
```

### Remove All Tasks

```powershell
.\scheduler\remove_tasks.ps1
```

---

## PowerShell Scripts Reference

### Start Watchers (`start_watchers.ps1`)

Starts all watcher processes in background mode with logging.

**What it does:**
- Starts File System Watcher (monitors `drop_folder/`)
- Starts Gmail Watcher (checks email every 2 min)
- Starts LinkedIn Watcher (monitors feed every 5 min)
- Logs all output to `logs/scheduler/` folder

**Manual run:**
```powershell
.\scheduler\start_watchers.ps1
```

### Stop Watchers (`stop_watchers.ps1`)

Gracefully stops all watcher processes.

**Manual run:**
```powershell
.\scheduler\stop_watchers.ps1
```

### Daily Briefing (`daily_briefing.ps1`)

Generates a comprehensive daily CEO briefing.

**What it does:**
1. Creates briefing request file in `Briefings/`
2. Triggers Qwen Code to analyze:
   - Accounting transactions (this week, MTD)
   - Completed tasks from `Done/`
   - Pending items in `Needs_Action/`
   - Business goals and deadlines
3. Generates formatted briefing document

**Manual run:**
```powershell
.\scheduler\daily_briefing.ps1
```

### Weekly Audit (`weekly_audit.ps1`)

Generates comprehensive weekly business audit (Sundays).

**What it does:**
1. Calculates week date range
2. Creates audit request file
3. Triggers Qwen Code to analyze:
   - Revenue (weekly, MTD, trends)
   - Task completion metrics
   - Bottlenecks and delays
   - Subscription usage audit
   - Social media performance
   - Proactive suggestions
4. Generates CEO Weekly Briefing

**Manual run:**
```powershell
.\scheduler\weekly_audit.ps1
```

---

## Log Files

All scheduled tasks log to `logs/scheduler/`:

| Log File | Content |
|----------|---------|
| `filesystem_watcher.log` | File system monitoring events |
| `gmail_watcher.log` | Gmail API operations |
| `linkedin_watcher.log` | LinkedIn operations |
| `daily_briefing.log` | Daily briefing generation |
| `weekly_audit.log` | Weekly audit generation |

**View logs:**
```powershell
# View latest log entries
Get-Content logs\scheduler\daily_briefing.log -Tail 20

# Follow log in real-time (like tail -f)
Get-Content logs\scheduler\gmail_watcher.log -Wait -Tail 10
```

---

## Troubleshooting

### Task Won't Run

**Check task history:**
1. Open Task Scheduler
2. Navigate to **AI_Employee** folder
3. Right-click task → **Properties**
4. Go to **History** tab
5. Review error messages

**Common issues:**
- **PowerShell execution policy:** Run `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`
- **Path not found:** Verify project path in XML files
- **Permission denied:** Ensure running as Administrator

### Watchers Don't Start

**Check if Python is in PATH:**
```powershell
python --version
```

**Check credentials:**
- Gmail: Ensure `crendentials.json` exists
- LinkedIn: Ensure you're logged in to Chrome

**Manual test:**
```powershell
python watchers\gmail_watcher.py AI_Employee_Vault
```

### Briefing Not Generated

**Check Qwen Code:**
```powershell
qwen --version
```

**Check vault structure:**
```powershell
dir AI_Employee_Vault\Briefings
```

**Manual generation:**
```powershell
qwen "Generate a daily briefing for today"
```

### Task Runs But Nothing Happens

**Check logs:**
```powershell
Get-Content logs\scheduler\daily_briefing.log -Tail 50
```

**Common causes:**
- No data to analyze (empty folders)
- Qwen Code not authenticated
- API rate limits

---

## Customization

### Change Schedule Times

1. Open the XML file in `scheduler\tasks\`
2. Find `<StartBoundary>` tag
3. Change time (format: `YYYY-MM-DDTHH:MM:SS`)
4. Re-import: `schtasks /Delete /TN "AI_Employee\TaskName" /F` then run setup again

**Example: Change daily briefing to 7:00 AM**
```xml
<StartBoundary>2026-03-12T07:00:00</StartBoundary>
```

### Add New Scheduled Tasks

1. Create PowerShell script for your task
2. Create XML file in `scheduler\tasks\` (copy existing as template)
3. Run `setup_tasks.ps1` to register

### Disable a Task Temporarily

**Via GUI:**
1. Open Task Scheduler
2. Right-click task → **Disable**

**Via Command:**
```powershell
schtasks /Change /TN "AI_Employee\Daily_Briefing" /Disable
```

**Re-enable:**
```powershell
schtasks /Change /TN "AI_Employee\Daily_Briefing" /Enable
```

---

## Best Practices

### 1. Review Logs Weekly
```powershell
# Check all logs from last week
Get-ChildItem logs\scheduler\*.log | Get-Content | Select-String "ERROR"
```

### 2. Monitor Task Success Rate
Check Task Scheduler → History tab for failure patterns.

### 3. Keep System Awake During Critical Times
If running overnight audits, ensure system doesn't sleep:
- Settings → System → Power & Sleep → Set to "Never" during work hours

### 4. Backup Task Definitions
```powershell
# Export all tasks
Export-ScheduledTask -TaskName "Start_Watchers" -TaskPath "\AI_Employee\" | Out-File tasks_backup.json
```

---

## Silver Tier Completion

With Task Scheduler setup complete, you now have:

✅ **Automated Watchers** - Start/stop automatically  
✅ **Daily Briefings** - Generated every morning at 8 AM  
✅ **Weekly Audits** - Comprehensive review every Sunday  
✅ **Human-in-the-Loop** - Approval workflow still requires your input  
✅ **Logging & Audit** - All actions logged for review  

**Silver Tier Status: 100% COMPLETE** ✓

---

## Next Steps

### Maintain Silver Tier
- Monitor logs for errors
- Review daily briefings
- Approve/reject pending actions daily

### Upgrade to Gold Tier
- Add Odoo accounting integration
- Facebook/Instagram integration
- Twitter/X integration
- Ralph Wiggum loop for autonomous task completion
- Enhanced error recovery

---

*For support, check logs in `logs/scheduler/` or review the main blueprint document.*
