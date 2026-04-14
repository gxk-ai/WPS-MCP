# WPS MCP Server Installation Script
# Run this script to install WPS MCP Server for Claude Code

param(
    [string]$WpsRoot = "",
    [string]$SkillDir = "",
    [bool]$AutoDetect = $true
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "WPS MCP Server Installation Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Detect WPS installation if not specified
if ($AutoDetect -and [string]::IsNullOrWhiteSpace($WpsRoot)) {
    Write-Host "Detecting WPS installation..." -ForegroundColor Yellow

    $possiblePaths = @(
        "C:\Program Files\Kingsoft\WPS Office",
        "C:\Program Files (x86)\Kingsoft\WPS Office",
        "D:\Program Files\Kingsoft\WPS Office",
        "D:\WPS Office"
    )

    foreach ($path in $possiblePaths) {
        if (Test-Path $path) {
            $WpsRoot = $path
            Write-Host "Found WPS at: $WpsRoot" -ForegroundColor Green
            break
        }
    }

    if ([string]::IsNullOrWhiteSpace($WpsRoot)) {
        Write-Host "WPS installation not found. Please specify manually." -ForegroundColor Red
        $WpsRoot = Read-Host "Enter WPS installation path"
    }
}

# Validate WPS path
if (-not (Test-Path $WpsRoot)) {
    Write-Host "Warning: WPS path does not exist: $WpsRoot" -ForegroundColor Yellow
    Write-Host "Installation will continue, but WPS features may not work." -ForegroundColor Yellow
}

# Set skill directory
if ([string]::IsNullOrWhiteSpace($SkillDir)) {
    $SkillDir = "$WpsRoot\Tools\wps-skills"
}

# Create skill directory
Write-Host "Creating skill directory: $SkillDir" -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path $SkillDir | Out-Null

# Install Python package
Write-Host "Installing WPS MCP Server Python package..." -ForegroundColor Yellow

try {
    pip install -e . 2>&1 | Out-Null
    Write-Host "Package installed successfully." -ForegroundColor Green
} catch {
    Write-Host "Failed to install package. Trying with alternate index..." -ForegroundColor Yellow
    pip install -e . -i https://pypi.tuna.tsinghua.edu.cn/simple 2>&1 | Out-Null
}

# Verify installation
$packageCheck = pip show wps-mcp-server 2>&1
if ($packageCheck -match "Name: wps-mcp-server") {
    Write-Host "Package verification: OK" -ForegroundColor Green
} else {
    Write-Host "Package verification: FAILED" -ForegroundColor Red
    Write-Host "Please check pip installation manually." -ForegroundColor Yellow
}

# Configure MCP for Claude Code
Write-Host "Configuring MCP for Claude Code..." -ForegroundColor Yellow

try {
    # Remove existing configuration if present
    claude mcp remove wps 2>&1 | Out-Null

    # Add new configuration
    $mcpCommand = "python -m wps_mcp_server --wps-root=\"$WpsRoot\""
    claude mcp add wps -- $mcpCommand 2>&1 | Out-Null

    Write-Host "MCP configuration added successfully." -ForegroundColor Green
} catch {
    Write-Host "Failed to configure MCP. Please run manually:" -ForegroundColor Yellow
    Write-Host "claude mcp add wps -- python -m wps_mcp_server --wps-root=\"$WpsRoot\"" -ForegroundColor White
}

# Create default skill file
$defaultSkillPath = "$SkillDir\SKILL.md"
if (-not (Test-Path $defaultSkillPath)) {
    Write-Host "Creating default skill file..." -ForegroundColor Yellow

    $skillContent = @"
# WPS MCP Skill

## Overview

This skill enables AI agents to control WPS Office through MCP protocol.

## Components

- **wps**: WPS Word (文字文档) - .docx, .doc, .txt
- **et**: WPS Excel (表格) - .xlsx, .xls, .csv
- **wpp**: WPS PowerPoint (演示) - .pptx, .ppt

## Available Tools

- detect_wps_environment
- open_document
- create_document
- read_document_content
- write_document_content
- save_document
- close_document
- list_sessions

## Quick Start

1. Call detect_wps_environment to verify WPS installation
2. Use open_document or create_document to start a session
3. Perform operations using document tools
4. Save and close when done
"@

    Set-Content -Path $defaultSkillPath -Value $skillContent -Encoding UTF8
    Write-Host "Default skill file created." -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "WPS Root: $WpsRoot" -ForegroundColor White
Write-Host "Skill Dir: $SkillDir" -ForegroundColor White
Write-Host ""
Write-Host "To verify installation, run:" -ForegroundColor Yellow
Write-Host "  claude mcp list" -ForegroundColor White
Write-Host ""
Write-Host "To use WPS MCP tools in Claude Code:" -ForegroundColor Yellow
Write-Host "  Call detect_wps_environment to check WPS status" -ForegroundColor White
Write-Host ""