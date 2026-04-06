$ProjectDir = $PSScriptRoot

Write-Host "=================================="
Write-Host "   Compatibility App Launcher"
Write-Host "=================================="
Write-Host ""

Write-Host "1. Installing Python dependencies..."
pip install -r "$ProjectDir\backend\requirements.txt"

Write-Host "2. Generating Synthetic Big Data..."
python "$ProjectDir\pipeline\data_generator.py"

Write-Host "3. Running Apache Spark Data Pipeline (Optional, requires Java/PySpark)..."
try {
    python "$ProjectDir\pipeline\spark_processor.py"
} catch {
    Write-Host "   [!] Spark processor skipped or failed. Ensure Java and PySpark are properly installed."
}

Write-Host "4. Starting Backend API Server (Port 8000)..."
$BackendProcess = Start-Process -PassThru -NoNewWindow -FilePath "python" -ArgumentList "-m uvicorn app:app --host 0.0.0.0 --port 8000" -WorkingDirectory "$ProjectDir\backend"

Write-Host "5. Starting Frontend Web Server (Port 3000)..."
$FrontendProcess = Start-Process -PassThru -NoNewWindow -FilePath "python" -ArgumentList "-m http.server 3000" -WorkingDirectory "$ProjectDir\frontend"

Write-Host "=================================="
Write-Host " Servers are starting up..."
Write-Host " - API: http://localhost:8000/api/compatibility"
Write-Host " - App: http://localhost:3000"
Write-Host "=================================="
Write-Host "Press [ENTER] to stop everything and exit."
$null = Read-Host

Write-Host "Stopping servers..."
Stop-Process -Id $BackendProcess.Id -ErrorAction SilentlyContinue
Stop-Process -Id $FrontendProcess.Id -ErrorAction SilentlyContinue

Write-Host "Done!"
