# AgentForge Demo Launcher
Write-Host "Starting AgentForge..." -ForegroundColor Cyan

try {
    Invoke-RestMethod -Uri "http://localhost:11434" -TimeoutSec 3 | Out-Null
    Write-Host "Ollama already running" -ForegroundColor Green
} catch {
    Start-Process powershell -ArgumentList "-NoExit","-Command","ollama serve"
    Start-Sleep -Seconds 4
}

Start-Process powershell -ArgumentList "-NoExit","-Command","cd D:\INFERRA_AI\agentforge; .\.venv\Scripts\Activate.ps1; .\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000"
Write-Host "Backend starting..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Start-Process powershell -ArgumentList "-NoExit","-Command","cd D:\INFERRA_AI\agentforge\frontend; npm run dev"
Write-Host "Frontend starting..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Start-Process "http://localhost:5173"
Write-Host "Done! Open http://localhost:5173" -ForegroundColor Green
Write-Host "Type: Screen resumes from emails and send acceptance or rejection" -ForegroundColor Cyan
