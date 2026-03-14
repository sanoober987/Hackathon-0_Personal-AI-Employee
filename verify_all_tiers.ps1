# All Tier Verification Script
# Verifies Bronze, Silver, and Gold Tier requirements

# Get the directory where this script is located
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$vaultPath = "$projectRoot\AI_Employee_Vault"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI EMPLOYEE FTE - ALL TIER VERIFICATION" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$passed = 0
$failed = 0
$total = 0
$results = @{
    Bronze = @{ Passed = 0; Total = 0 }
    Silver = @{ Passed = 0; Total = 0 }
    Gold = @{ Passed = 0; Total = 0 }
}

function Test-Requirement {
    param(
        [string]$Name,
        [scriptblock]$Test,
        [string]$Details,
        [string]$Tier = "General"
    )

    $script:total++
    $results[$Tier].Total++
    
    Write-Host "[$Tier] $Name" -ForegroundColor Yellow

    try {
        $result = & $Test
        if ($result) {
            Write-Host "  [PASS]" -ForegroundColor Green
            if ($Details) { Write-Host "  $Details" -ForegroundColor Gray }
            $script:passed++
            $results[$Tier].Passed++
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

# =============================================================================
# BRONZE TIER
# =============================================================================
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "BRONZE TIER REQUIREMENTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Test-Requirement "Obsidian Vault Exists" {
    Test-Path "$vaultPath\Dashboard.md"
} "Dashboard.md found" "Bronze"

Test-Requirement "Company Handbook Exists" {
    Test-Path "$vaultPath\Company_Handbook.md"
} "Company_Handbook.md found" "Bronze"

Test-Requirement "Business Goals Exists" {
    Test-Path "$vaultPath\Business_Goals.md"
} "Business_Goals.md found" "Bronze"

Test-Requirement "Basic Folder Structure" {
    (Test-Path "$vaultPath\Inbox") -and
    (Test-Path "$vaultPath\Needs_Action") -and
    (Test-Path "$vaultPath\Done")
} "Inbox/, Needs_Action/, Done/ folders exist" "Bronze"

Test-Requirement "At Least One Watcher Script" {
    $watchers = @("filesystem_watcher.py", "gmail_watcher.py", "linkedin_watcher.py")
    $found = $watchers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
    $found.Count -ge 1
} "Watcher scripts found" "Bronze"

Test-Requirement "Qwen Code Available" {
    $null -ne (Get-Command qwen -ErrorAction SilentlyContinue)
} "Qwen Code CLI found" "Bronze"

Test-Requirement "Agent Skills Configured" {
    Test-Path "$projectRoot\skills-lock.json"
} "skills-lock.json exists" "Bronze"

# =============================================================================
# SILVER TIER
# =============================================================================
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SILVER TIER REQUIREMENTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Test-Requirement "2+ Watcher Scripts" {
    $watchers = @("filesystem_watcher.py", "gmail_watcher.py", "linkedin_watcher.py", "whatsapp_watcher.py")
    $foundWatchers = $watchers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
    $foundWatchers.Count -ge 2
} "Found $($foundWatchers.Count) watchers" "Silver"

Test-Requirement "LinkedIn Posting Capability" {
    $content = Get-Content "$projectRoot\watchers\linkedin_watcher.py" -Raw
    $content -match '--post'
} "linkedin_watcher.py has --post parameter" "Silver"

Test-Requirement "Plans Folder Exists" {
    Test-Path "$vaultPath\Plans"
} "Plans/ folder exists for reasoning loop" "Silver"

Test-Requirement "MCP Server Configuration" {
    Test-Path "$projectRoot\mcp-config.json"
} "mcp-config.json exists" "Silver"

Test-Requirement "Approval Workflow Folders" {
    (Test-Path "$vaultPath\Pending_Approval") -and
    (Test-Path "$vaultPath\Approved") -and
    (Test-Path "$vaultPath\Rejected")
} "Pending_Approval/, Approved/, Rejected/ folders exist" "Silver"

Test-Requirement "Email MCP Skill" {
    $skills = Get-Content "$projectRoot\skills-lock.json" | ConvertFrom-Json
    $skills.skills.PSObject.Properties.Name -contains "email-mcp"
} "email-mcp skill registered" "Silver"

Test-Requirement "Task Scheduler Scripts" {
    (Test-Path "$projectRoot\scheduler\start_watchers.ps1") -and
    (Test-Path "$projectRoot\scheduler\stop_watchers.ps1") -and
    (Test-Path "$projectRoot\scheduler\daily_briefing.ps1") -and
    (Test-Path "$projectRoot\scheduler\weekly_audit.ps1")
} "All scheduler PowerShell scripts exist" "Silver"

Test-Requirement "Task Scheduler Documentation" {
    Test-Path "$projectRoot\scheduler\README.md"
} "Scheduler README.md exists" "Silver"

# =============================================================================
# GOLD TIER
# =============================================================================
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GOLD TIER REQUIREMENTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Test-Requirement "Odoo Docker Compose" {
    Test-Path "$projectRoot\odoo\docker-compose.yml"
} "Odoo Docker configuration exists" "Gold"

Test-Requirement "Odoo MCP Server" {
    Test-Path "$projectRoot\watchers\odoo_mcp_server.py"
} "Odoo MCP server script exists" "Gold"

Test-Requirement "Facebook Watcher" {
    Test-Path "$projectRoot\watchers\facebook_watcher.py"
} "Facebook watcher script exists" "Gold"

Test-Requirement "Instagram Watcher" {
    Test-Path "$projectRoot\watchers\instagram_watcher.py"
} "Instagram watcher script exists" "Gold"

Test-Requirement "Twitter Watcher (NEW)" {
    Test-Path "$projectRoot\watchers\twitter_watcher.py"
} "Twitter/X watcher script exists" "Gold"

Test-Requirement "Social Media MCP Server" {
    Test-Path "$projectRoot\watchers\social_media_mcp_server.py"
} "Social media MCP server exists" "Gold"

Test-Requirement "Weekly Briefing Generator" {
    Test-Path "$projectRoot\watchers\weekly_ceo_briefing.py"
} "Briefing generator script exists" "Gold"

Test-Requirement "Briefings Folder" {
    Test-Path "$vaultPath\Briefings"
} "Briefings folder exists" "Gold"

Test-Requirement "Audit Logger" {
    Test-Path "$projectRoot\watchers\audit_logger.py"
} "Audit logger module exists" "Gold"

Test-Requirement "Orchestrator (NEW)" {
    Test-Path "$projectRoot\orchestrator\orchestrator.py"
} "Orchestrator master process exists" "Gold"

Test-Requirement "Ralph Wiggum Handler (NEW)" {
    Test-Path "$projectRoot\orchestrator\ralph_handler.py"
} "Ralph Wiggum autonomous handler exists" "Gold"

Test-Requirement "Multiple MCP Servers (3+)" {
    $mcpServers = @("odoo_mcp_server.py", "social_media_mcp_server.py", "email_mcp_server.py")
    $foundMCPs = $mcpServers | Where-Object { Test-Path "$projectRoot\watchers\$_" }
    $foundMCPs.Count -ge 3
} "Found $($foundMCPs.Count) MCP servers" "Gold"

Test-Requirement "Error Handling in Watchers" {
    $content = Get-Content "$projectRoot\watchers\gmail_watcher.py" -Raw
    ($content -match 'try\s*{') -and ($content -match 'catch\s*{') -or ($content -match 'except')
} "Error handling implemented" "Gold"

# =============================================================================
# RESULTS
# =============================================================================
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "VERIFICATION RESULTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Calculate tier status
$bronzeComplete = $results.Bronze.Passed -eq $results.Bronze.Total
$silverComplete = $results.Silver.Passed -eq $results.Silver.Total
$goldComplete = $results.Gold.Passed -eq $results.Gold.Total

# Display tier results
$bronzeStatus = if ($bronzeComplete) { "COMPLETE" } else { "INCOMPLETE" }
$bronzeColor = if ($bronzeComplete) { "Green" } else { "Red" }
Write-Host "Bronze Tier:   $bronzeStatus ($($results.Bronze.Passed)/$($results.Bronze.Total))" -ForegroundColor $bronzeColor

$silverStatus = if ($silverComplete) { "COMPLETE" } else { "INCOMPLETE" }
$silverColor = if ($silverComplete) { "Green" } else { "Yellow" }
Write-Host "Silver Tier:   $silverStatus ($($results.Silver.Passed)/$($results.Silver.Total))" -ForegroundColor $silverColor

$goldStatus = if ($goldComplete) { "COMPLETE" } else { "INCOMPLETE" }
$goldColor = if ($goldComplete) { "Green" } else { "Yellow" }
Write-Host "Gold Tier:     $goldStatus ($($results.Gold.Passed)/$($results.Gold.Total))" -ForegroundColor $goldColor

Write-Host ""
Write-Host "========================================" -ForegroundColor White
Write-Host "OVERALL SUMMARY" -ForegroundColor White
Write-Host "========================================" -ForegroundColor White
Write-Host ""
Write-Host "Total Tests:  $total" -ForegroundColor White
Write-Host "Passed:       $passed" -ForegroundColor Green
Write-Host "Failed:       $failed" -ForegroundColor $(if ($failed -gt 0) { "Red" } else { "Green" })
Write-Host "Success Rate: $([math]::Round($passed / $total * 100, 1))%" -ForegroundColor Cyan
Write-Host ""

# Final determination
if ($bronzeComplete -and $silverComplete -and $goldComplete) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "🥇 GOLD TIER ACHIEVED! 🥇" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "All tier requirements have been met!" -ForegroundColor White
    Write-Host ""
    Write-Host "Next Steps:" -ForegroundColor Yellow
    Write-Host "1. Monitor Odoo: docker-compose ps" -ForegroundColor Cyan
    Write-Host "2. Review weekly briefings: AI_Employee_Vault/Briefings/" -ForegroundColor Cyan
    Write-Host "3. Audit logs: logs/audit/" -ForegroundColor Cyan
    Write-Host "4. Expand functionality with more watchers" -ForegroundColor Cyan
    Write-Host ""
} elseif ($bronzeComplete -and $silverComplete) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "🥈 SILVER TIER ACHIEVED!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Silver tier complete. Continue to Gold tier." -ForegroundColor White
    Write-Host ""
} elseif ($bronzeComplete) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "🥉 BRONZE TIER ACHIEVED!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Bronze tier complete. Continue to Silver tier." -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "IN PROGRESS" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Continue implementing tier requirements." -ForegroundColor White
    Write-Host ""
}

# Export results to JSON
$results | ConvertTo-Json | Out-File "$projectRoot\verification_results.json"
Write-Host "Results exported to: verification_results.json" -ForegroundColor Gray
Write-Host ""
