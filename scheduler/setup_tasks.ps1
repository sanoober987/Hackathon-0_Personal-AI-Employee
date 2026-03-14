# AI Employee Task Scheduler Setup
# Registers all scheduled tasks with Windows Task Scheduler
# Run as Administrator

$projectRoot = "C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE"
$tasksPath = "$projectRoot\scheduler\tasks"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI Employee Task Scheduler Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Right-click on PowerShell and select 'Run as Administrator', then run:" -ForegroundColor Yellow
    Write-Host "  .\scheduler\setup_tasks.ps1" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

Write-Host "Running as Administrator: YES" -ForegroundColor Green
Write-Host ""

# Create task folder structure
Write-Host "Creating task folder structure..." -ForegroundColor Yellow
schtasks /Create /TN "AI_Employee" /TR "cmd.exe /c echo AI_Employee folder" /SC ONCE /ST 00:00 /F 2>$null
Write-Host "  ✓ AI_Employee folder created" -ForegroundColor Green
Write-Host ""

# Define all tasks to register
$tasks = @(
    @{
        Name = "Start_Watchers"
        Xml = "StartWatchers.xml"
        Description = "Start all AI Employee watchers at system startup"
    },
    @{
        Name = "Stop_Watchers"
        Xml = "StopWatchers.xml"
        Description = "Stop all watchers at 11:00 PM daily"
    },
    @{
        Name = "Daily_Briefing"
        Xml = "DailyBriefing.xml"
        Description = "Generate Daily CEO Briefing at 8:00 AM"
    },
    @{
        Name = "Weekly_Audit"
        Xml = "WeeklyAudit.xml"
        Description = "Generate Weekly Business Audit on Sundays at 10:00 PM"
    }
)

# Register each task
foreach ($task in $tasks) {
    $taskName = $task.Name
    $taskXml = $task.Xml
    $taskDesc = $task.Description
    
    $xmlPath = "$tasksPath\$taskXml"
    
    Write-Host "Registering: $taskName" -ForegroundColor Cyan
    Write-Host "  Description: $taskDesc" -ForegroundColor Gray
    Write-Host "  XML Path: $xmlPath" -ForegroundColor Gray
    
    if (!(Test-Path $xmlPath)) {
        Write-Host "  ✗ ERROR: XML file not found!" -ForegroundColor Red
        continue
    }
    
    # Import and register the task
    $result = schtasks /Create /TN "AI_Employee\$taskName" /XML "$xmlPath" /F 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Task registered successfully!" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Failed to register task: $result" -ForegroundColor Red
    }
    Write-Host ""
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Registered Tasks:" -ForegroundColor Yellow
Write-Host "  • AI_Employee\Start_Watchers    - Starts watchers at logon" -ForegroundColor White
Write-Host "  • AI_Employee\Stop_Watchers     - Stops watchers at 11:00 PM daily" -ForegroundColor White
Write-Host "  • AI_Employee\Daily_Briefing    - Generates briefing at 8:00 AM daily" -ForegroundColor White
Write-Host "  • AI_Employee\Weekly_Audit      - Generates audit on Sundays at 10:00 PM" -ForegroundColor White
Write-Host ""
Write-Host "To view tasks:" -ForegroundColor Yellow
Write-Host "  Open Task Scheduler → Task Scheduler Library → AI_Employee" -ForegroundColor Gray
Write-Host ""
Write-Host "To run a task manually:" -ForegroundColor Yellow
Write-Host "  schtasks /Run /TN 'AI_Employee\Start_Watchers'" -ForegroundColor Gray
Write-Host ""
Write-Host "To remove all tasks:" -ForegroundColor Yellow
Write-Host "  .\scheduler\remove_tasks.ps1" -ForegroundColor Cyan
Write-Host ""
