$ErrorActionPreference = 'Stop'

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $ProjectRoot '.venv\Scripts\python.exe'
$Requirements = Join-Path $ProjectRoot 'requirements.txt'
$ModelPath = Join-Path $ProjectRoot 'models\random_forest_model.pkl'

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   ?? AI Car Fault Diagnosis - Web Chatbot" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

if (Test-Path $VenvPython) {
    & $VenvPython -c "import sys"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "??  Existing virtual environment is broken. Recreating..." -ForegroundColor Yellow
        Remove-Item (Join-Path $ProjectRoot '.venv') -Recurse -Force
        & python -m venv (Join-Path $ProjectRoot '.venv')
    }
} else {
    Write-Host "??  Creating local virtual environment..." -ForegroundColor Yellow
    & python -m venv (Join-Path $ProjectRoot '.venv')
}

Write-Host "? Using local environment: $VenvPython" -ForegroundColor Green
Write-Host "? Installing/updating dependencies..." -ForegroundColor Green
& $VenvPython -m pip install --upgrade pip | Out-Host
& $VenvPython -m pip install -r $Requirements | Out-Host

if (-not (Test-Path $ModelPath)) {
    Write-Host "??  Models not found. Training models..." -ForegroundColor Yellow
    & $VenvPython (Join-Path $ProjectRoot 'train_model.py')
    Write-Host ""
}

Write-Host "? Starting Flask server..." -ForegroundColor Green
Write-Host "? Open browser to: http://localhost:5000" -ForegroundColor Green
Write-Host ""

& $VenvPython (Join-Path $ProjectRoot 'app.py')

# Keep window open if script closes unexpectedly
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
