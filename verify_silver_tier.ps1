# Silver Tier Verification Script
# Verifies all Silver Tier requirements are met

$projectRoot = "C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE"
$vaultPath = "$projectRoot\AI_Employee_Vault"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SILVER TIER VERIFICATION" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$passed = 0
$failed = 0
$total = 0

function Test-Requirement {
    param(
        [string]$Name,
        [scriptblock]$Test,
        [string]$Details
    )
    
    $script:total++
    Write-Host "Checking: $Name" -ForegroundColor Yellow
    
    try {
        $result = & $Test
        if ($result) {
            Write-Host "  [PASS]" -ForegroundColor Green
            if ($Details) { Write-Host "  $Details" -ForegroundColor Gray }
            $script:passed++
            return $true
        } else {
            Write-Host "  [FAIL]" -ForegroundColor Red
            $script:failed++
            return $false
        }
    } catch {
        Write-Host "  [ERROR]: $_" -ForegroundColor Red
        $script:failed++
        return $false
    }
}

Write-Host "--- BRONZE TIER REQUIREMENTS ---" -ForegroundColor Cyan
Write-Host ""

# Bronze 1: Obsidian Vault Structure
Test-Requirement "Obsidian Vault Exists" {
    Test-Path "$vaultPath\Dashboard.md"
} "Dashboard.md found"

Test-Requirement "Company Handbook Exists" {
    Test-Path "$vaultPath\Company_Handbook.md"
} "Company_Handbook.md found"

Test-Requirement "Basic Folder Structure" {
    (Test-Path "$vaultPath\Inbox") -and 
    (Test-Path "$vaultPath\Needs_Action") -and 
    (Test-Path "$vaultPath\Done")
} "Inbox/, Needs_Action/, Done/ folders exist"

# Bronze 2: One Working Watcher
Test-Requirement "At Least One Watcher Script" {
    $watchers = @("filesystem_watcher.py", "gmail_watcher.py", "linkedin_watcher.py")
    $found = $watchers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
    $found.Count -ge 1
} "Watcher scripts found"

# Bronze 3: Qwen Code Integration
Test-Requirement "Qwen Code Available" {
    $null -ne (Get-Command qwen -ErrorAction SilentlyContinue)
} "Qwen Code CLI found"

# Bronze 4: Agent Skills
Test-Requirement "Agent Skills Configured" {
    Test-Path "$projectRoot\skills-lock.json"
} "skills-lock.json exists"

Write-Host ""
Write-Host "--- SILVER TIER REQUIREMENTS ---" -ForegroundColor Cyan
Write-Host ""

# Silver 1: Multiple Watchers
$watchers = @("filesystem_watcher.py", "gmail_watcher.py", "linkedin_watcher.py", "whatsapp_watcher.py")
$foundWatchers = $watchers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
Test-Requirement "2+ Watcher Scripts" {
    $foundWatchers.Count -ge 2
} "Found $($foundWatchers.Count) watchers"

# Silver 2: LinkedIn Posting
Test-Requirement "LinkedIn Posting Capability" {
    $content = Get-Content "$projectRoot\watchers\linkedin_watcher.py" -Raw
    $content -match '--post'
} "linkedin_watcher.py has --post parameter"

# Silver 3: Plan.md Support
Test-Requirement "Qwen Reasoning Loop (Plan.md)" {
    (Test-Path "$vaultPath\Plans") -or (Test-Path "$vaultPath\Plans\Plan_Template.md")
} "Plans/ folder or Plan_Template.md exists"

# Silver 4: MCP Server
Test-Requirement "MCP Server Configuration" {
    Test-Path "$projectRoot\mcp-config.json"
} "mcp-config.json exists"

# Silver 5: Approval Workflow
Test-Requirement "Approval Workflow Folders" {
    (Test-Path "$vaultPath\Pending_Approval") -and 
    (Test-Path "$vaultPath\Approved") -and 
    (Test-Path "$vaultPath\Rejected")
} "Pending_Approval/, Approved/, Rejected/ folders exist"

Test-Requirement "Approval Workflow Skill" {
    $skills = Get-Content "$projectRoot\skills-lock.json" | ConvertFrom-Json
    $skills.skills.PSObject.Properties.Name -contains "approval-workflow"
} "approval-workflow skill registered"

# Silver 6: Email MCP
Test-Requirement "Email MCP Skill" {
    $skills = Get-Content "$projectRoot\skills-lock.json" | ConvertFrom-Json
    $skills.skills.PSObject.Properties.Name -contains "email-mcp"
} "email-mcp skill registered"

# Silver 7: Skills Configuration
Test-Requirement "Skills Configuration Complete" {
    $skills = Get-Content "$projectRoot\skills-lock.json" | ConvertFrom-Json
    $skillCount = $skills.skills.PSObject.Properties.Name.Count
    $skillCount -ge 6
} "$skillCount skills registered"

# Silver 8: Task Scheduler (NEW - Completing Silver)
Test-Requirement "Task Scheduler Scripts" {
    (Test-Path "$projectRoot\scheduler\start_watchers.ps1") -and
    (Test-Path "$projectRoot\scheduler\stop_watchers.ps1") -and
    (Test-Path "$projectRoot\scheduler\daily_briefing.ps1") -and
    (Test-Path "$projectRoot\scheduler\weekly_audit.ps1")
} "All scheduler PowerShell scripts exist"

Test-Requirement "Task Scheduler XML Definitions" {
    (Test-Path "$projectRoot\scheduler\tasks\StartWatchers.xml") -and
    (Test-Path "$projectRoot\scheduler\tasks\StopWatchers.xml") -and
    (Test-Path "$projectRoot\scheduler\tasks\DailyBriefing.xml") -and
    (Test-Path "$projectRoot\scheduler\tasks\WeeklyAudit.xml")
} "All task XML files exist"

Test-Requirement "Task Scheduler Setup Script" {
    Test-Path "$projectRoot\scheduler\setup_tasks.ps1"
} "setup_tasks.ps1 exists"

Test-Requirement "Task Scheduler Documentation" {
    Test-Path "$projectRoot\scheduler\README.md"
} "Scheduler README.md exists"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "VERIFICATION RESULTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$bronzeStatus = if ($passed -ge 4) { "COMPLETE" } else { "INCOMPLETE" }
$bronzeColor = if ($passed -ge 4) { "Green" } else { "Red" }
Write-Host "Bronze Tier:  $bronzeStatus" -ForegroundColor $bronzeColor

$silverStatus = if ($passed -eq $total) { "COMPLETE (100%)" } else { "INCOMPLETE" }
$silverColor = if ($passed -eq $total) { "Green" } else { "Yellow" }
Write-Host "Silver Tier:  $silverStatus" -ForegroundColor $silverColor

Write-Host ""
Write-Host "Total Tests:  $total" -ForegroundColor White
Write-Host "Passed:       $passed" -ForegroundColor Green
Write-Host "Failed:       $failed" -ForegroundColor $(if ($failed -gt 0) { "Red" } else { "Green" })
Write-Host ""

if ($passed -eq $total) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "CONGRATULATIONS!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "All Silver Tier requirements have been met." -ForegroundColor White
    Write-Host ""
    Write-Host "Next Steps:" -ForegroundColor Yellow
    Write-Host "1. Run scheduler setup: .\scheduler\setup_tasks.ps1" -ForegroundColor Cyan
    Write-Host "2. Re-authenticate Gmail: python authenticate_gmail.py" -ForegroundColor Cyan
    Write-Host "3. Start watchers: .\scheduler\start_watchers.ps1" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host "Some requirements are not met. Review failed tests above." -ForegroundColor Yellow
    Write-Host ""
}
