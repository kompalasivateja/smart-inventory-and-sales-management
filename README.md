# 📦 Smart Inventory & Sales Management System

A full-stack web app for a small shop: manage products and suppliers, order stock, bill customers with GST, download PDF invoices and track sales on a dashboard.

![Dashboard](docs/screenshots/dashboard.png)

## Features

- **Login with JWT**, with automatic token refresh
- **Two roles**: Manager (full access) and Cashier (billing and product list only; cannot see cost or profit)
- **Products**: add, edit, delete, search, low-stock status
- **Suppliers**: add, edit, delete
- **Purchase orders**: create, receive (adds stock) or cancel
- **Billing**: multi-item cart, per-product GST, stock reduced automatically, overselling blocked
- **Invoices**: PDF download
- **Dashboard**: revenue, gross profit, stock value, 30-day chart, top products, low-stock alerts

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, React Router, Axios, Recharts, CSS |
| Backend | Django 5, Django REST Framework, Simple JWT |
| Database | SQLite (default) or PostgreSQL |
| PDF | ReportLab |

```mermaid
flowchart LR
    UI[React + Vite] -- REST + JWT --> API[Django REST Framework]
    API --> DB[(SQLite / PostgreSQL)]
    API --> PDF[PDF invoice]
```

## Getting started

You need **Python 3.10+** and **Node.js 20+**.

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo     # optional sample data
python manage.py runserver
```

The API runs at http://127.0.0.1:8000 and the admin panel at http://127.0.0.1:8000/admin.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and log in with the superuser you created.

### Adding a cashier

In the admin panel, add a user and leave **Staff status** unticked. Tick it to make the user a Manager.

## API

All endpoints except the two token ones need `Authorization: Bearer <token>`.

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/api/token/` | Log in | Public |
| POST | `/api/token/refresh/` | New access token | Public |
| GET | `/api/me/` | Current user and role | All |
| GET | `/api/products/?search=` | List products | All |
| POST, PUT, PATCH, DELETE | `/api/products/` `/{id}/` | Change products | Manager |
| All | `/api/suppliers/` | Suppliers | Manager |
| GET, POST | `/api/purchases/` | Purchase orders | Manager |
| POST | `/api/purchases/{id}/receive/` or `/cancel/` | Close an order | Manager |
| POST | `/api/sales/checkout/` | Create a sale | All |
| GET | `/api/sales/` | Sales (cashiers see their own) | All |
| GET | `/api/sales/{id}/invoice/` | Invoice PDF | All |
| GET | `/api/low-stock/` | Low-stock products | All |
| GET | `/api/dashboard/` | Summary figures | Manager |

Checkout request body:

```json
{ "customer_name": "Walk-in", "items": [{ "product": 1, "quantity": 2 }] }
```

## Tests

```bash
cd backend
python manage.py test
```

GitHub Actions runs these tests and the frontend build on every push.

## Configuration

Settings come from environment variables; see `backend/.env.example` (set them in your shell or host) and `frontend/.env.example` (copy to `frontend/.env`). To use PostgreSQL, set `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD`.

## Project structure

```
backend/
  config/            Django settings and URLs
  inventory/         models, serializers, views, business rules, tests
frontend/
  src/pages/         one file per screen
  src/components/    layout and shared UI
docs/screenshots/    images used in this README
```

## Screenshots

| Billing | Products |
|---|---|
| ![Billing](docs/screenshots/billing.png) | ![Products](docs/screenshots/products.png) |

| Purchases | Sales history |
|---|---|
| ![Purchases](docs/screenshots/purchases.png) | ![Sales](docs/screenshots/sales.png) |

## Limitations and future work

This is a portfolio project, not a certified billing system.

- No returns, refunds, discounts or CGST/SGST split
- Lists are not paginated
- Login tokens are kept in browser local storage
- No production deployment setup (HTTPS, application server, static files)

## Author

**Reddy Uday Kiran Reddy**

## License

[MIT](LICENSE)
