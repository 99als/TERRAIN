Write-Host "🚀 Starting TERRAIN Chatbot Development Environment..." -ForegroundColor Cyan

# Function to check if a port is in use
function Test-PortInUse {
    param($port)
    $listener = [System.Net.Sockets.TcpListener]$port
    try {
        $listener.Start()
        $listener.Stop()
        return $false
    } catch {
        return $true
    }
}

# Kill process using port if needed
function Clear-Port {
    param($port)
    if (Test-PortInUse $port) {
        Write-Host "🔄 Clearing port $port..." -ForegroundColor Yellow
        $processId = (Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue).OwningProcess
        if ($processId) {
            Stop-Process -Id $processId -Force
            Start-Sleep -Seconds 2
        }
    }
}

# Clear ports that might be in use
Clear-Port 5002
Clear-Port 19006

# Start Firebase Functions Backend
Write-Host "📡 Starting Firebase Functions Backend..." -ForegroundColor Green
$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    firebase emulators:start --only functions
}

# Wait a bit for backend to initialize
Start-Sleep -Seconds 5

# Start Frontend
Write-Host "🌐 Starting Frontend Development Server..." -ForegroundColor Green
$frontendJob = Start-Job -ScriptBlock {
    Set-Location "$using:PWD\frontend\chatbot-app"
    npm run web
}

Write-Host "`n✨ Development servers are starting up!" -ForegroundColor Cyan
Write-Host "📍 Backend URL: http://localhost:5002/terrain-6a837/us-central1" -ForegroundColor White
Write-Host "📍 Frontend will open automatically in your browser" -ForegroundColor White
Write-Host "`n💡 Press Ctrl+C to stop all servers`n" -ForegroundColor Yellow

try {
    # Keep script running and show job output
    while ($true) {
        Receive-Job $backendJob
        Receive-Job $frontendJob
        Start-Sleep -Seconds 1
    }
} finally {
    # Cleanup on script exit
    Write-Host "`n🛑 Stopping development servers..." -ForegroundColor Yellow
    Stop-Job $backendJob, $frontendJob
    Remove-Job $backendJob, $frontendJob
}