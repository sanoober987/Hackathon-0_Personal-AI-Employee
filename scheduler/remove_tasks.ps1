# AI Employee Task Scheduler Cleanup
# Removes all scheduled tasks from Windows Task Scheduler
# Run as Administrator

Write-Host "========================================" -ForegroundColor Yellow
Write-Host "AI Employee Task Scheduler Cleanup" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Right-click on PowerShell and select 'Run as Administrator', then run:" -ForegroundColor Yellow
    Write-Host "  .\scheduler\remove_tasks.ps1" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

Write-Host "Running as Administrator: YES" -ForegroundColor Green
Write-Host ""

# Confirm deletion
Write-Host "This will REMOVE all AI Employee scheduled tasks." -ForegroundColor Red
Write-Host ""
$confirmation = Read-Host "Are you sure you want to continue? (y/n)"

if ($confirmation -ne 'y' -and $confirmation -ne 'Y') {
    Write-Host "Cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host ""

# Tasks to remove
$tasks = @(
    "Start_Watchers",
    "Stop_Watchers",
    "Daily_Briefing",
    "Weekly_Audit"
)

# Remove each task
foreach ($taskName in $tasks) {
    Write-Host "Removing: AI_Employee\$taskName" -ForegroundColor Cyan
    
    $result = schtasks /Delete /TN "AI_Employee\$taskName" /F 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Task removed successfully!" -ForegroundColor Green
    } else {
        Write-Host "  - Task not found or already removed" -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Cleanup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "All AI Employee scheduled tasks have been removed." -ForegroundColor White
Write-Host ""
