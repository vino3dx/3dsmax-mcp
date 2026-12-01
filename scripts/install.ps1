$ErrorActionPreference = "Stop"

$Repo = "vino3dx/3dsmax-mcp"
$TempDir = Join-Path $env:TEMP ("3dsmax-mcp-install-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
$ZipPath = Join-Path $TempDir "3dsmax-mcp-full.zip"

Write-Host "=== 3dsmax-mcp One-Click Installer (MCP Server + 3ds Max Bridge) ===" -ForegroundColor Cyan

# Locate Python 3 (python or py -3)
$PyExe = $null
$PyArgs = @()
if (Get-Command python -ErrorAction SilentlyContinue) {
    $PyExe = "python"
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $PyExe = "py"
    $PyArgs = @("-3")
} else {
    Write-Host "Error: Python 3.8+ is not installed or not in PATH. Please install Python 3 first." -ForegroundColor Red
    exit 1
}

New-Item -ItemType Directory -Force -Path $TempDir | Out-Null

try {
    $DownloadUrl = $null
    try {
        $Release = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repo/releases/latest" -Headers @{ "User-Agent" = "3dsmax-mcp-installer" }
        # Prefer the full all-in-one archive when multiple zip assets exist in a release
        $Asset = $Release.assets | Where-Object { $_.name -like "*-full.zip" } | Select-Object -First 1
        if (-not $Asset) {
            $Asset = $Release.assets | Where-Object { $_.name -like "*.zip" -and $_.name -notlike "*-max-bridge.zip" -and $_.name -notlike "*-mcp-server.zip" } | Select-Object -First 1
        }
        if ($Asset) {
            $DownloadUrl = $Asset.browser_download_url
            Write-Host "Found latest release: $($Release.tag_name) ($($Asset.name))" -ForegroundColor Green
        }
    } catch {
        # Fallback to main branch archive if no release asset is found
    }

    if (-not $DownloadUrl) {
        $DownloadUrl = "https://github.com/$Repo/archive/refs/heads/main.zip"
        Write-Host "Downloading latest main branch archive..." -ForegroundColor Yellow
    } else {
        Write-Host "Downloading $DownloadUrl ..." -ForegroundColor Cyan
    }

    Invoke-WebRequest -Uri $DownloadUrl -OutFile $ZipPath -UseBasicParsing

    $ExtractDir = Join-Path $TempDir "extracted"
    Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force

    # Find the directory containing scripts/install.py
    $InstallScript = Get-ChildItem -Path $ExtractDir -Recurse -Filter "install.py" | Where-Object { $_.FullName -like "*scripts*install.py" } | Select-Object -First 1
    if (-not $InstallScript) {
        throw "Could not find scripts/install.py in the downloaded archive."
    }

    $ProjectRoot = Split-Path (Split-Path $InstallScript.FullName -Parent) -Parent
    Push-Location $ProjectRoot
    try {
        Write-Host "Installing MCP server, 3ds Max MAXScript bridge, and client configs..." -ForegroundColor Cyan
        & $PyExe @PyArgs "scripts/install.py" "--yes"
        if ($LASTEXITCODE -ne 0) {
            throw "install.py exited with code $LASTEXITCODE"
        }
    } finally {
        Pop-Location
    }

    Write-Host ""
    Write-Host "Installation complete! Restart 3ds Max and your AI client to use 3dsmax-mcp." -ForegroundColor Green
} finally {
    if (Test-Path $TempDir) {
        Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}
