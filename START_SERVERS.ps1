# Real Estate Agency - Start Both Servers
# Run this script to launch both backend and frontend servers

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Real Estate Agency - Server Startup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Use the executables directly. This avoids PowerShell execution-policy issues
# with Activate.ps1 and npm.ps1 on locked-down Windows installations.
$projectRoot = $PSScriptRoot
$backendCommand = "Set-Location -LiteralPath '$projectRoot\backend'; & '.\venv\Scripts\python.exe' '.\manage.py' runserver"
$frontendCommand = "Set-Location -LiteralPath '$projectRoot\frontend'; & '.\node_modules\.bin\vite.cmd' --host"

# Start Backend in new window
Write-Host "Starting Django Backend Server..." -ForegroundColor Green
Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $backendCommand

# Wait a moment for backend to start
Start-Sleep -Seconds 3

# Start Frontend in new window
Write-Host "Starting React Frontend Server..." -ForegroundColor Green
Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $frontendCommand

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "✅ Servers Starting!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend (Django):  http://localhost:8000" -ForegroundColor Yellow
Write-Host "Frontend (React):  http://localhost:5173 or 5174" -ForegroundColor Yellow
Write-Host "Django Admin:      http://localhost:8000/admin" -ForegroundColor Yellow
Write-Host "   Username: admin" -ForegroundColor Gray
Write-Host "   Password: admin123" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C in each window to stop the servers" -ForegroundColor Magenta
Write-Host ""
