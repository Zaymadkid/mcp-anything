#!/usr/bin/env pwsh
# MCP-Anything Installer for Windows
# Usage: iex (iwr https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.ps1)

param(
    [string]$Servers = "all",
    [string]$PythonPath = "",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "  MCP-Anything Installer" -ForegroundColor Cyan
Write-Host "  Making ALL Software MCP-Native" -ForegroundColor DarkCyan
Write-Host ""

# Detect Python
if ($PythonPath -eq "") {
    $PythonPath = (Get-Command python -ErrorAction SilentlyContinue)?.Source
    if (-not $PythonPath) {
        Write-Host "ERROR: Python not found. Install Python 3.10+ first." -ForegroundColor Red
        exit 1
    }
}
Write-Host "Using Python: $PythonPath" -ForegroundColor Green

$AllServers = @("blender", "gimp", "browser", "libreoffice", "obs", "inkscape", "clihub", "godot", "unity")

$ToInstall = if ($Servers -eq "all") { $AllServers } else { $Servers -split "," }

foreach ($server in $ToInstall) {
    Write-Host "Installing mcp-anything-$server..." -ForegroundColor Yellow
    if (-not $DryRun) {
        & $PythonPath -m pip install "mcp-anything-$server" -q
        Write-Host "  OK" -ForegroundColor Green
    } else {
        Write-Host "  [dry-run] would install mcp-anything-$server"
    }
}

Write-Host ""
Write-Host "Detecting your IDE/agent..." -ForegroundColor Cyan

# Detect Claude Desktop
$ClaudeConfig = "$env:APPDATA\Claude\claude_desktop_config.json"
if (Test-Path "$env:APPDATA\Claude") {
    Write-Host "Detected: Claude Desktop" -ForegroundColor Green
    $config = @{ mcpServers = @{} }
    foreach ($server in $ToInstall) {
        $config.mcpServers["mcp-anything-$server"] = @{
            command = $PythonPath
            args = @("-m", "mcp_anything.$server")
        }
    }
    if (-not $DryRun) {
        $config | ConvertTo-Json -Depth 5 | Set-Content $ClaudeConfig
        Write-Host "  Claude Desktop configured: $ClaudeConfig" -ForegroundColor Green
    }
}

# Detect OpenCode
$OpenCodeConfig = "$env:USERPROFILE\.config\opencode\opencode.jsonc"
if (Test-Path (Split-Path $OpenCodeConfig)) {
    Write-Host "Detected: OpenCode" -ForegroundColor Green
    Write-Host "  Add to mcp section of $OpenCodeConfig manually or follow docs/INSTALL.md" -ForegroundColor Yellow
}

# Detect Cursor
$CursorConfig = "$env:USERPROFILE\.cursor\mcp.json"
if (Test-Path "$env:USERPROFILE\.cursor") {
    Write-Host "Detected: Cursor" -ForegroundColor Green
    $config = @{ mcpServers = @{} }
    foreach ($server in $ToInstall) {
        $config.mcpServers["mcp-anything-$server"] = @{
            command = $PythonPath
            args = @("-m", "mcp_anything.$server")
        }
    }
    if (-not $DryRun) {
        $config | ConvertTo-Json -Depth 5 | Set-Content $CursorConfig
        Write-Host "  Cursor configured: $CursorConfig" -ForegroundColor Green
    }
}

# Detect Continue.dev (VS Code)
$ContinueConfig = "$env:USERPROFILE\.continue\config.json"
if (Test-Path (Split-Path $ContinueConfig)) {
    Write-Host "Detected: Continue.dev (VS Code)" -ForegroundColor Green
    Write-Host "  See docs/INSTALL.md for Continue.dev configuration" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host "Restart your IDE/agent to load the new MCP servers." -ForegroundColor Cyan
Write-Host ""
Write-Host "Available tools:" -ForegroundColor White
foreach ($server in $ToInstall) {
    Write-Host "  mcp-anything-$server -> python -m mcp_anything.$server" -ForegroundColor Gray
}
