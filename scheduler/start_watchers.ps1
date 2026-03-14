# Start All AI Employee Watchers
# This script starts all watcher processes in the background

$projectRoot = "C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE"
$vaultPath = "AI_Employee_Vault"
$dropFolder = "drop_folder"
$logDir = "$projectRoot\logs\scheduler"

# Create log directory if it doesn't exist
if (!(Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir | Out-Null
}

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Host "[$timestamp] Starting AI Employee Watchers..." -ForegroundColor Green

# Start File System Watcher
Write-Host "[$timestamp] Starting File System Watcher..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoProfile", "-WindowStyle Hidden", "-Command", "& { 
    Set-Location '$projectRoot'
    Start-Transcript '$logDir\filesystem_watcher.log' -Append
    python watchers\filesystem_watcher.py $vaultPath $dropFolder
    Stop-Transcript
}"

# Wait a moment for initialization
Start-Sleep -Seconds 2

# Start Gmail Watcher
Write-Host "[$timestamp] Starting Gmail Watcher..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoProfile", "-WindowStyle Hidden", "-Command", "& { 
    Set-Location '$projectRoot'
    Start-Transcript '$logDir\gmail_watcher.log' -Append
    python watchers\gmail_watcher.py $vaultPath
    Stop-Transcript
}"

# Wait a moment for initialization
Start-Sleep -Seconds 2

# Start LinkedIn Watcher
Write-Host "[$timestamp] Starting LinkedIn Watcher..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoProfile", "-WindowStyle Hidden", "-Command", "& { 
    Set-Location '$projectRoot'
    Start-Transcript '$logDir\linkedin_watcher.log' -Append
    python watchers\linkedin_watcher.py $vaultPath
    Stop-Transcript
}"

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Host "[$timestamp] All watchers started successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Running Processes:" -ForegroundColor Yellow
Get-Process python | Where-Object { $_.CommandLine -like "*watcher*" } | Select-Object Id, CommandLine
