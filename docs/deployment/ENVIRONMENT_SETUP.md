# FashionFlow Local Environment Setup

## Backend (Windows PowerShell)
```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow\backend
python manage.py migrate
python manage.py seed_fashionflow
python manage.py runserver 127.0.0.1:8000
```

## Switching to MySQL
Set these environment variables before running migrations:
```powershell
$env:DB_ENGINE="mysql"
$env:DB_NAME="fashionflow"
$env:DB_USER="fashionflow_user"
$env:DB_PASSWORD="your-password"
$env:DB_HOST="127.0.0.1"
$env:DB_PORT="3306"
```

## Frontend (Windows PowerShell)
```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow\frontend
npm.cmd install
npm.cmd run dev
```
