# offRez Startup Script
Write-Host "Starting offRez Accommodation Platform..." -ForegroundColor Green

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\.venv\Scripts\activate.bat"

# Run migrations
Write-Host "Running database migrations..." -ForegroundColor Yellow
python manage.py migrate

# Populate sample data
Write-Host "Populating sample data..." -ForegroundColor Yellow
python manage.py populate_data

# Collect static files
Write-Host "Collecting static files..." -ForegroundColor Yellow
python manage.py collectstatic --noinput 2>$null

# Start Django development server
Write-Host "Starting Django server..." -ForegroundColor Green
Write-Host "Access the web app at: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "Access admin panel at: http://127.0.0.1:8000/admin" -ForegroundColor Cyan
Write-Host "" -ForegroundColor White
Write-Host "To create an admin user, run:" -ForegroundColor Yellow
Write-Host "python manage.py createsuperuser" -ForegroundColor Yellow
Write-Host "" -ForegroundColor White

python manage.py runserver
