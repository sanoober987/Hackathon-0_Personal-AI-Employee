# Quick Start Guide - AI Employee FTE

## Start the System (Windows)

### Option 1: Start All Watchers (Recommended)

```powershell
# Open PowerShell in the project directory
cd D:\Hackathon-0\Personal-Employee-FTE

# Start all watchers using scheduler
.\scheduler\start_watchers.ps1
```

### Option 2: Start Individual Components

```bash
# 1. Start File System Watcher
start /B python watchers/filesystem_watcher.py AI_Employee_Vault drop_folder

# 2. Start Gmail Watcher (requires OAuth setup)
start /B python watchers/gmail_watcher.py AI_Employee_Vault

# 3. Start LinkedIn Watcher (requires login)
start /B python watchers/linkedin_watcher.py AI_Employee_Vault

# 4. Start Orchestrator (daemon mode)
start /B python orchestrator/orchestrator.py AI_Employee_Vault --daemon

# 5. Start Watchdog (health monitor)
start /B python orchestrator/watchdog.py AI_Employee_Vault --daemon
```

## Test the System

### 1. Drop a Test File

```bash
# Create a test file in the drop folder
echo "Test document for processing" > drop_folder\test.txt
```

### 2. Wait for Detection

The File System Watcher will detect the new file within 5 seconds and create:
- `AI_Employee_Vault/Needs_Action/FILE_test.txt`
- `AI_Employee_Vault/Needs_Action/META_test.md`

### 3. Check Dashboard

Open `AI_Employee_Vault/Dashboard.md` in Obsidian to see:
- Pending tasks count
- Recent activity
- System status

### 4. Process with Qwen

```bash
qwen "Check the Needs_Action folder and process all pending items according to Company_Handbook rules"
```

## Monitor Health

### Watchdog Status

```bash
python orchestrator/watchdog.py AI_Employee_Vault --status
```

### Health Report

```bash
python orchestrator/watchdog.py AI_Employee_Vault --report
```

### View Logs

```bash
# Orchestrator logs
type logs\orchestrator.log

# Watchdog logs
type logs\watchdog.log

# Audit logs
type logs\audit\%date:~-4,4%-%date:~-7,2%-%date:~-10,2%.json
```

## Stop the System

```powershell
# Stop all watchers
.\scheduler\stop_watchers.ps1
```

## Troubleshooting

### Watcher Not Detecting Files

1. Check if watcher is running: `tasklist | findstr python`
2. Check logs: `type logs\orchestrator.log`
3. Restart watcher: Stop and start again

### Qwen Not Processing

1. Verify Qwen is installed: `qwen --version`
2. Check Qwen path in orchestrator
3. Run manually: `qwen "Process Needs_Action folder"`

### High Disk Usage Warning

The watchdog monitors disk usage. If you see warnings:
1. Clean up old logs: `del /Q logs\*.log.*`
2. Archive old audit logs
3. Clear temp files

## Next Steps

1. **Configure Gmail**: Run `python authenticate_gmail.py`
2. **Configure LinkedIn**: Run `python watchers/linkedin_watcher.py AI_Employee_Vault --login`
3. **Setup Odoo**: `cd odoo && docker-compose up -d`
4. **Deploy to Cloud**: See `deployments/CLOUD_DEPLOYMENT.md`

---

**For full documentation:**
- [README.md](../README.md) - Project overview
- [Architecture.md](../Architecture.md) - System architecture
- [CLOUD_DEPLOYMENT.md](../deployments/CLOUD_DEPLOYMENT.md) - Cloud deployment
