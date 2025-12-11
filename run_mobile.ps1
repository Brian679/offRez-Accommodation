# Run offRez Mobile App
Write-Host "Starting offRez Mobile Application..." -ForegroundColor Green

# Activate virtual environment
& ".\.venv\Scripts\activate.bat"

# Navigate to mobile app directory and run
cd mobile_app
Write-Host "Launching mobile app..." -ForegroundColor Yellow
Write-Host "" -ForegroundColor White
Write-Host "Note: Make sure the Django backend is running on http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "" -ForegroundColor White

python main.py
