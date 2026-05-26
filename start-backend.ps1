Set-Location "$PSScriptRoot\backend"
if (-not (Test-Path "venv")) { python -m venv venv; .\venv\Scripts\pip install -r requirements.txt }
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }

$port = 8000
$inUse = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if ($inUse) {
    $pid = $inUse.OwningProcess | Select-Object -First 1
    Write-Host "Port $port is in use by PID $pid. Stopping old process..."
    Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
}

.\venv\Scripts\uvicorn main:app --reload --host 0.0.0.0 --port $port
