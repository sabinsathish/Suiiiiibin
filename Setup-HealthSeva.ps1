#!/usr/bin/env powershell
<#
.SYNOPSIS
    Health Seva Asterisk Docker Setup Script
    
.DESCRIPTION
    Automated setup and deployment script for Docker-based Asterisk system on Windows
    
.PARAMETER Action
    Setup - Initialize everything
    Start  - Start services
    Stop   - Stop services
    Restart - Restart services
    Status - Check service status
    Logs   - View logs
    Clean  - Remove containers/volumes (WARNING: deletes data)
    
.EXAMPLE
    .\Setup-HealthSeva.ps1 -Action Setup
    .\Setup-HealthSeva.ps1 -Action Start
    .\Setup-HealthSeva.ps1 -Action Logs -Follow
#>

param(
    [Parameter(ValueFromPipeline=$true)]
    [ValidateSet("Setup", "Start", "Stop", "Restart", "Status", "Logs", "Test", "Clean")]
    [string]$Action = "Setup",
    
    [switch]$Follow
)

# Colors
$Script:Success = 'Green'
$Script:Error = 'Red'
$Script:Info = 'Cyan'
$Script:Warning = 'Yellow'

function Write-Status {
    param(
        [string]$Message,
        [ValidateSet("Success", "Error", "Info", "Warning")]
        [string]$Type = "Info"
    )
    $Color = $Script:$Type
    Write-Host "[$Type] $Message" -ForegroundColor $Color
}

function Test-DockerInstalled {
    try {
        $version = & docker --version 2>&1
        Write-Status "Docker found: $version" -Type Success
        return $true
    } catch {
        Write-Status "Docker not installed! Download from https://www.docker.com/products/docker-desktop" -Type Error
        return $false
    }
}

function Test-DockerRunning {
    try {
        & docker ps > $null 2>&1
        Write-Status "Docker daemon is running" -Type Success
        return $true
    } catch {
        Write-Status "Docker daemon not running. Start Docker Desktop." -Type Error
        return $false
    }
}

function New-RequiredDirectories {
    Write-Status "Creating required directories..." -Type Info
    
    $dirs = @(
        "docker-asterisk\logs",
        "docker-asterisk\monitor",
        "docker-asterisk\audio",
        "recordings"
    )
    
    foreach ($dir in $dirs) {
        if (-not (Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
            Write-Status "Created: $dir" -Type Success
        } else {
            Write-Status "Already exists: $dir" -Type Info
        }
    }
}

function New-EnvironmentFile {
    Write-Status "Creating .env file..." -Type Info
    
    $envFile = ".env"
    
    if (Test-Path $envFile) {
        Write-Status ".env already exists, skipping" -Type Warning
        return
    }
    
    $envContent = @"
DATABASE_URL=sqlite:////app/health_seva.db
ASTERISK_HOST=docker.for.win.localhost
ASTERISK_AMI_PORT=5038
ASTERISK_AMI_USER=healthseva
ASTERISK_AMI_SECRET=healthseva_ami_secret
FASTAPI_URL=http://localhost:8000
EMERGENCY_EXTENSION=5000
SIP_PASSWORD=1234
ADMIN_PHONE=9980878406
ADMIN_PASSWORD=admin123
JWT_SECRET=health-seva-dev-secret
JWT_EXPIRE_MINUTES=1440
"@
    
    Set-Content -Path $envFile -Value $envContent -Encoding UTF8
    Write-Status "Created .env file" -Type Success
}

function Invoke-Setup {
    Write-Status "================================================" -Type Info
    Write-Status "Health Seva – Docker Asterisk Setup" -Type Info
    Write-Status "================================================" -Type Info
    
    # Check prerequisites
    if (-not (Test-DockerInstalled)) { exit 1 }
    if (-not (Test-DockerRunning)) { exit 1 }
    
    # Create directories
    New-RequiredDirectories
    
    # Create .env
    New-EnvironmentFile
    
    # Verify config files
    Write-Status "Verifying configuration files..." -Type Info
    $configs = @(
        "docker-asterisk\conf\pjsip.conf",
        "docker-asterisk\conf\extensions.conf"
    )
    
    foreach ($config in $configs) {
        if (Test-Path $config) {
            $lines = @(Get-Content $config | Measure-Object).Count
            Write-Status "✓ $config ($lines lines)" -Type Success
        } else {
            Write-Status "✗ MISSING: $config" -Type Error
        }
    }
    
    # Start services
    Write-Status "Starting Docker services..." -Type Info
    Write-Status "This may take 30-60 seconds on first run..." -Type Warning
    
    & docker-compose up -d --build 2>&1 | ForEach-Object { Write-Host $_ }
    
    # Wait for services
    Start-Sleep -Seconds 10
    
    # Check status
    Write-Status "Checking service health..." -Type Info
    $health = Invoke-Health
    
    if ($health) {
        Write-Status "================================================" -Type Success
        Write-Status "✓ Setup Complete!" -Type Success
        Write-Status "================================================" -Type Success
        Write-Status "Next steps:" -Type Info
        Write-Status "  1. Download Zoiper: https://www.zoiper.com/" -Type Info
        Write-Status "  2. Create account 1001 with password 1234" -Type Info
        Write-Status "  3. Create account 2001 with password 1234" -Type Info
        Write-Status "  4. Dial 5000 from Zoiper (1001)" -Type Info
        Write-Status "  5. Open dashboard: http://localhost:3000" -Type Info
    } else {
        Write-Status "Setup completed but services may still be starting..." -Type Warning
        Write-Status "Check logs: .\Setup-HealthSeva.ps1 -Action Logs -Follow" -Type Warning
    }
}

function Invoke-Start {
    Write-Status "Starting services..." -Type Info
    & docker-compose up -d
    Start-Sleep -Seconds 5
    Invoke-Status
}

function Invoke-Stop {
    Write-Status "Stopping services..." -Type Info
    & docker-compose down
    Start-Sleep -Seconds 2
    Invoke-Status
}

function Invoke-Restart {
    Write-Status "Restarting services..." -Type Info
    & docker-compose restart
    Start-Sleep -Seconds 10
    Invoke-Status
}

function Invoke-Status {
    Write-Status "Service Status:" -Type Info
    Write-Status "================================================" -Type Info
    & docker-compose ps
    Write-Status "================================================" -Type Info
    
    # Test endpoints
    Write-Status "Testing endpoints..." -Type Info
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 5 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Status "✓ FastAPI Backend (port 8000)" -Type Success
        } else {
            Write-Status "✗ FastAPI Backend (port 8000) - HTTP $($response.StatusCode)" -Type Error
        }
    } catch {
        Write-Status "✗ FastAPI Backend (port 8000) - Connection failed" -Type Error
    }
    
    try {
        $result = & docker exec health-seva-asterisk asterisk -rx "core show version" 2>&1
        if ($result -match "Asterisk") {
            Write-Status "✓ Asterisk PBX (port 5060)" -Type Success
        } else {
            Write-Status "✗ Asterisk PBX (port 5060) - Not responding" -Type Error
        }
    } catch {
        Write-Status "✗ Asterisk PBX (port 5060) - Docker exec failed" -Type Error
    }
}

function Invoke-Health {
    $maxRetries = 10
    $retries = 0
    
    while ($retries -lt $maxRetries) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 3 -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                return $true
            }
        } catch {
            # Service not ready yet
        }
        
        $retries++
        if ($retries -lt $maxRetries) {
            Write-Host "." -NoNewline
            Start-Sleep -Seconds 3
        }
    }
    
    return $false
}

function Invoke-Logs {
    Write-Status "Showing logs (Ctrl+C to stop)..." -Type Info
    
    if ($Follow) {
        & docker-compose logs -f
    } else {
        & docker-compose logs --tail 50
    }
}

function Invoke-Test {
    Write-Status "Running system tests..." -Type Info
    
    Write-Status "1. Checking Docker status..." -Type Info
    & docker-compose ps
    
    Write-Status "`n2. Testing Asterisk..." -Type Info
    try {
        $version = & docker exec health-seva-asterisk asterisk -rx "core show version" 2>&1
        Write-Status $version -Type Success
        
        Write-Status "`n3. Checking SIP endpoints..." -Type Info
        $endpoints = & docker exec health-seva-asterisk asterisk -rx "pjsip list endpoints" 2>&1
        Write-Status $endpoints -Type Info
    } catch {
        Write-Status "Failed to access Asterisk" -Type Error
    }
    
    Write-Status "`n4. Testing FastAPI..." -Type Info
    try {
        $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5
        Write-Status "Status: $($health.status)" -Type Success
        Write-Status "Provider: $($health.provider)" -Type Success
    } catch {
        Write-Status "FastAPI not responding" -Type Error
    }
    
    Write-Status "`n5. Checking recordings..." -Type Info
    $recordings = Get-ChildItem -Path "recordings" -Filter "*.wav" -ErrorAction SilentlyContinue | Measure-Object
    Write-Status "Found $($recordings.Count) recordings" -Type Info
}

function Invoke-Clean {
    Write-Status "WARNING: This will remove containers and data!" -Type Warning
    $confirm = Read-Host "Type 'yes' to confirm"
    
    if ($confirm -ne "yes") {
        Write-Status "Cancelled" -Type Info
        return
    }
    
    Write-Status "Stopping containers..." -Type Info
    & docker-compose down -v
    
    Write-Status "Cleaning up Docker images..." -Type Info
    & docker system prune -f
    
    Write-Status "Cleanup complete" -Type Success
}

# Main execution
switch ($Action) {
    "Setup" { Invoke-Setup }
    "Start" { Invoke-Start }
    "Stop" { Invoke-Stop }
    "Restart" { Invoke-Restart }
    "Status" { Invoke-Status }
    "Logs" { Invoke-Logs }
    "Test" { Invoke-Test }
    "Clean" { Invoke-Clean }
    default { Invoke-Setup }
}
