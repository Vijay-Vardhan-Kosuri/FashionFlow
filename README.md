# FashionFlow – Clothing Business Management Platform

A production-oriented clothing retail, wholesale, warehouse, procurement, and commerce management platform built with **React + TypeScript + Vite + Tailwind CSS** and **Django + Django REST Framework + JWT + MySQL/SQLite + Celery/Redis**.

## Quick Start (Localhost)

### 1. Backend (Django REST API)
```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow\backend
python manage.py migrate
python manage.py seed_fashionflow
python manage.py runserver 127.0.0.1:8000
```
- API Root: `http://127.0.0.1:8000/api/v1/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- Health Check: `http://127.0.0.1:8000/api/health/`

### 2. Frontend (React + Vite)
```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow\frontend
npm.cmd install
npm.cmd run dev
```
- Open: `http://localhost:5173`

### 3. Development Accounts
| Role | Email | Password |
| --- | --- | --- |
| Super Admin | `admin@fashionflow.local` | `Admin@123` |
| Business Owner | `owner@fashionflow.local` | `Fashion@123` |
| Inventory Manager | `inventory@fashionflow.local` | `Fashion@123` |
| Product Manager | `product@fashionflow.local` | `Fashion@123` |
| Warehouse Manager | `warehouse@fashionflow.local` | `Fashion@123` |
| Sales Manager | `sales@fashionflow.local` | `Fashion@123` |
| Finance Manager | `finance@fashionflow.local` | `Fashion@123` |
| Marketing Manager | `marketing@fashionflow.local` | `Fashion@123` |
| Customer Support | `support@fashionflow.local` | `Fashion@123` |
| Supplier | `supplier@fashionflow.local` | `Fashion@123` |
| Customer | `customer@fashionflow.local` | `Fashion@123` |

## Testing
```powershell
# Backend (127 pytest files)
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow\backend
python -m pytest

# Frontend (Vitest)
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow\frontend
npm.cmd test
```

## Docker Compose (MySQL + Redis + Django + React)
```powershell
cd C:\Users\HP\.gemini\antigravity\scratch\fashionflow
docker compose up --build
```
