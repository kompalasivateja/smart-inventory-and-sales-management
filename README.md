# Smart Inventory & Sales Management System

Full-stack MVP using Django REST Framework, React, and SQLite. Includes product CRUD, supplier CRUD, low-stock warnings, purchase orders with stock receiving, sales checkout with stock deduction, invoice PDFs, and dashboard metrics.

## Requirements
- Python 3.10+
- Node.js 18+

## Run backend
```bash
cd backend
python -m venv venv
# Windows: venv\\Scripts\\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations inventory
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Backend: http://127.0.0.1:8000
Admin: http://127.0.0.1:8000/admin
API login: POST /api/token/ with username and password.

## Run frontend
Open another terminal:
```bash
cd frontend
npm install
npm run dev
```
Frontend: http://localhost:5173

Log in with the Django superuser credentials. The React app stores the JWT access token locally for this learning/demo version.

## Main endpoints
- GET/POST `/api/products/`
- GET/POST `/api/suppliers/`
- GET/POST `/api/purchases/`
- POST `/api/purchases/{id}/receive/`
- GET `/api/low-stock/`
- GET `/api/dashboard/`
- GET `/api/sales/`
- POST `/api/sales/checkout/` with `{ "customer_name":"Walk-in", "items":[{"product":1,"quantity":2}] }`
- GET `/api/sales/{id}/invoice/`

## Notes before production
This is a runnable portfolio MVP, not a production-ready accounting system. For production, configure environment-based secrets, PostgreSQL, HTTPS, secure token refresh/logout, user roles and permissions, audit logs, pagination, input validation, backups, and robust invoice tax/numbering. The invoice endpoint requires JWT authentication; use an authenticated download flow rather than opening the URL directly in a production frontend. Purchase receiving and sales are transaction-protected. Add tests for concurrent checkout, refunds, tax, and purchase workflows.
