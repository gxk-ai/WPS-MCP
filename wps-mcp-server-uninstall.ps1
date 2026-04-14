# WPS MCP Server Uninstallation Script
# Run this script to remove WPS MCP Server from Claude Code

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "WPS MCP Server Uninstallation Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Remove MCP configuration
Write-Host "Removing MCP configuration..." -ForegroundColor Yellow

try {
    claude mcp remove wps 2>&1 | Out-Null
    Write-Host "MCP configuration removed." -ForegroundColor Green
} catch {
    Write-Host "MCP configuration not found or already removed." -ForegroundColor Yellow
}

# Uninstall Python package
Write-Host "Uninstalling Python package..." -ForegroundColor Yellow

try {
    pip uninstall -y wps-mcp-server 2>&1 | Out-Null
    Write-Host "Package uninstalled successfully." -ForegroundColor Green
} catch {
    Write-Host "Package not found or already uninstalled." -ForegroundColor Yellow
}

# Ask about skill files
$keepSkills = Read-Host "Keep skill files? (Y/n)"
if ($keepSkills -ne "Y" -and $keepSkills -ne "y" -and $keepSkills -ne "") {
    Write-Host "Removing skill files..." -ForegroundColor Yellow

    $skillDirs = @(
        "$env:USERPROFILE\.claude\wps-skills",
        "C:\Program Files\Kingsoft\WPS Office\Tools\wps-skills"
    )

    foreach ($dir in $skillDirs) {
        if (Test-Path $dir) {
            Remove-Item -Recurse -Force $dir 2>&1 | Out-Null
            Write-Host "Removed: $dir" -ForegroundColor Green
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Uninstallation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To reinstall, run:" -ForegroundColor Yellow
Write-Host "  wps-mcp-server-install.ps1" -ForegroundColor White
Write-Host ""