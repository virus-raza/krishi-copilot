$ErrorActionPreference = "Stop"

Write-Host "Running backend tests..."
Push-Location backend
.venv\Scripts\python.exe -m pytest tests
Pop-Location

Write-Host "Running frontend build..."
Push-Location frontend
npm run build
Pop-Location

Write-Host "Running knowledge ingestion..."
backend\.venv\Scripts\python.exe scripts\ingest_knowledge.py

Write-Host "Smoke check complete."
