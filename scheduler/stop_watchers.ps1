# Stop All AI Employee Watchers
# This script gracefully stops all watcher processes

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Host "[$timestamp] Stopping AI Employee Watchers..." -ForegroundColor Yellow

# Find all watcher processes
$watcherProcesses = Get-Process python -ErrorAction SilentlyContinue | Where-Object {
    $_.CommandLine -like "*watcher*" -or $_.CommandLine -like "*mcp*"
}

if ($watcherProcesses) {
    Write-Host "Found $($watcherProcesses.Count) watcher process(s):" -ForegroundColor Cyan
    $watcherProcesses | ForEach-Object {
        Write-Host "  - PID: $($_.Id), Command: $($_.CommandLine)" -ForegroundColor Gray
    }
    
    # Stop each process
    foreach ($process in $watcherProcesses) {
        Write-Host "Stopping PID $($process.Id)..." -ForegroundColor Yellow
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    }
    
    Write-Host "[$timestamp] All watchers stopped." -ForegroundColor Green
} else {
    Write-Host "[$timestamp] No watcher processes found running." -ForegroundColor Gray
}
