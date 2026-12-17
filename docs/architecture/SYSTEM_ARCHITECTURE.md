# FashionFlow System Architecture

FashionFlow is structured as a modular monorepo:
- **Backend**: Django + Django REST Framework (`backend/apps/*`), JWT auth via SimpleJWT, MySQL primary database (`DB_ENGINE=mysql`) with SQLite option for rapid local development and automated testing, Celery + Redis for async workflows, drf-spectacular for OpenAPI/Swagger documentation.
- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS, TanStack Query for server state caching and invalidation, Axios with automatic JWT refresh interceptor, Recharts for live analytics, Lucide React icons.
- **RBAC**: Centralized 16-role permission matrix enforced independently on every protected backend API endpoint (`HasRBACPermission`) and mirrored in the frontend (`ProtectedRoute`, `PermissionGate`, dynamic sidebar).
- **Audit Trail**: Every sensitive action (login, failed login, permission/role change, stock adjustment, order cancellation, export, unauthorized attempt) is recorded in `audit_logs`.
