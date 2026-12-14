# PowerShell script to start Flask and run API tests

Write-Host "=" * 70
Write-Host "STARTING FLASK AND TESTING APIs"
Write-Host "=" * 70
Write-Host ""

# Activate virtual environment
Write-Host "1. Activating virtual environment..."
.\venv\Scripts\Activate.ps1

# Start Flask in background
Write-Host "2. Starting Flask backend server..."
$flaskJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    .\venv\Scripts\Activate.ps1
    python app.py
}

Write-Host "   Flask job started (Job ID: $($flaskJob.Id))"
Write-Host "   Waiting 5 seconds for server to initialize..."
Start-Sleep -Seconds 5

# Check if Flask is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:5000/api/analytics/status" -TimeoutSec 5 -ErrorAction Stop
    Write-Host "   ✅ Flask server is running"
    Write-Host ""
} catch {
    Write-Host "   ❌ Flask server failed to start"
    Write-Host "   Error: $_"
    Stop-Job -Job $flaskJob
    Remove-Job -Job $flaskJob
    exit 1
}

# Run API tests
Write-Host "3. Running API endpoint tests..."
Write-Host ""
python test_api_endpoints.py

# Stop Flask
Write-Host ""
Write-Host "4. Stopping Flask server..."
Stop-Job -Job $flaskJob
Remove-Job -Job $flaskJob
Write-Host "   ✅ Flask server stopped"
Write-Host ""

Write-Host "=" * 70
Write-Host "TESTING COMPLETE"
Write-Host "=" * 70
