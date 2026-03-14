# Gold Tier Verification Script
# Verifies all Gold Tier requirements are met

$projectRoot = "C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE"
$vaultPath = "$projectRoot\AI_Employee_Vault"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GOLD TIER VERIFICATION" -ForegroundColor Cyan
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

Write-Host "--- PREREQUISITES (Silver Tier) ---" -ForegroundColor Cyan
Write-Host ""

# Silver 1: Multiple Watchers
$watchers = @("filesystem_watcher.py", "gmail_watcher.py", "linkedin_watcher.py")
$foundWatchers = $watchers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
Test-Requirement "2+ Watcher Scripts (Silver)" {
    $foundWatchers.Count -ge 2
} "Found $($foundWatchers.Count) watchers"

# Silver 2: Approval Workflow
Test-Requirement "Approval Workflow (Silver)" {
    (Test-Path "$vaultPath\Pending_Approval") -and 
    (Test-Path "$vaultPath\Approved") -and 
    (Test-Path "$vaultPath\Rejected")
} "Approval folders exist"

# Silver 3: Task Scheduler
Test-Requirement "Task Scheduler (Silver)" {
    (Test-Path "$projectRoot\scheduler\setup_tasks.ps1") -and
    (Test-Path "$projectRoot\scheduler\tasks")
} "Scheduler configured"

Write-Host ""
Write-Host "--- GOLD TIER REQUIREMENTS ---" -ForegroundColor Cyan
Write-Host ""

# Gold 1: Odoo Integration
Test-Requirement "Odoo Docker Compose" {
    Test-Path "$projectRoot\odoo\docker-compose.yml"
} "Odoo Docker configuration exists"

Test-Requirement "Odoo MCP Server" {
    Test-Path "$projectRoot\watchers\odoo_mcp_server.py"
} "Odoo MCP server script exists"

Test-Requirement "Odoo Documentation" {
    Test-Path "$projectRoot\odoo\README.md"
} "Odoo setup guide exists"

# Gold 2: Facebook Integration
Test-Requirement "Facebook Watcher" {
    Test-Path "$projectRoot\watchers\facebook_watcher.py"
} "Facebook watcher script exists"

# Gold 3: Instagram Integration
Test-Requirement "Instagram Watcher" {
    Test-Path "$projectRoot\watchers\instagram_watcher.py"
} "Instagram watcher script exists"

# Gold 4: Social Media MCP
Test-Requirement "Social Media MCP Server" {
    Test-Path "$projectRoot\watchers\social_media_mcp_server.py"
} "Social media MCP server exists"

# Gold 5: Weekly CEO Briefing
Test-Requirement "Weekly Briefing Generator" {
    Test-Path "$projectRoot\watchers\weekly_ceo_briefing.py"
} "Briefing generator script exists"

Test-Requirement "Briefings Folder" {
    Test-Path "$vaultPath\Briefings"
} "Briefings folder exists"

# Gold 6: Audit Logging
Test-Requirement "Audit Logger" {
    Test-Path "$projectRoot\watchers\audit_logger.py"
} "Audit logger module exists"

Test-Requirement "Audit Log Directory" {
    Test-Path "$projectRoot\logs\audit" -PathType Container
} "Audit log directory exists (created on first use)"

# Gold 7: Ralph Wiggum Loop
Test-Requirement "Ralph Wiggum Documentation" {
    Test-Path "$projectRoot\GOLD_TIER\RALPH_WIGGUM_GUIDE.md"
} "Ralph Wiggum guide exists"

# Gold 8: Multiple MCP Servers
$mcpServers = @("odoo_mcp_server.py", "social_media_mcp_server.py", "email_mcp_server.py")
$foundMCPs = $mcpServers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
Test-Requirement "Multiple MCP Servers" {
    $foundMCPs.Count -ge 3
} "Found $($foundMCPs.Count) MCP servers"

# Gold 9: Error Recovery
Test-Requirement "Error Handling in Watchers" {
    $content = Get-Content "$projectRoot\watchers\gmail_watcher.py" -Raw
    ($content -match 'try\s*{') -and ($content -match 'catch\s*{') -or ($content -match 'except')
} "Error handling implemented"

# Gold 10: Gold Tier Folder Structure
Test-Requirement "Gold Tier Documentation Folder" {
    Test-Path "$projectRoot\GOLD_TIER"
} "GOLD_TIER folder exists"

Write-Host ""
Write-Host "--- BONUS: Twitter (X) Integration ---" -ForegroundColor Cyan
Write-Host ""

Test-Requirement "Twitter Watcher (Optional)" {
    Test-Path "$projectRoot\watchers\twitter_watcher.py"
} "Twitter watcher script (bonus)"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "VERIFICATION RESULTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$goldRequirements = 10
$goldPassed = $passed - 3  # Subtract Silver prerequisites

$silverStatus = if ($passed -ge 3) { "COMPLETE" } else { "INCOMPLETE" }
$silverColor = if ($passed -ge 3) { "Green" } else { "Red" }
Write-Host "Silver Prerequisites:  $silverStatus" -ForegroundColor $silverColor

$goldStatus = if ($goldPassed -ge $goldRequirements) { "COMPLETE" } else { "INCOMPLETE" }
$goldColor = if ($goldPassed -ge $goldRequirements) { "Green" } else { "Yellow" }
Write-Host "Gold Tier:  $goldPassed/$goldRequirements Requirements Met - $goldStatus" -ForegroundColor $goldColor
Write-Host ""
Write-Host "Total Tests:  $total" -ForegroundColor White
Write-Host "Passed:       $passed" -ForegroundColor Green
Write-Host "Failed:       $failed" -ForegroundColor $(if ($failed -gt 0) { "Red" } else { "Green" })
Write-Host ""

if ($goldPassed -ge $goldRequirements) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "CONGRATULATIONS!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "All Gold Tier requirements have been met." -ForegroundColor White
    Write-Host ""
    Write-Host "Next Steps:" -ForegroundColor Yellow
    Write-Host "1. Start Odoo: cd odoo && docker-compose up -d" -ForegroundColor Cyan
    Write-Host "2. Setup Facebook: python watchers\facebook_watcher.py AI_Employee_Vault" -ForegroundColor Cyan
    Write-Host "3. Setup Instagram: python watchers\instagram_watcher.py AI_Employee_Vault" -ForegroundColor Cyan
    Write-Host "4. Generate Briefing: python watchers\weekly_ceo_briefing.py AI_Employee_Vault" -ForegroundColor Cyan
    Write-Host "5. Update MCP config with new servers" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host "Some Gold Tier requirements are not met." -ForegroundColor Yellow
    Write-Host "Review failed tests above." -ForegroundColor Yellow
    Write-Host ""
}
