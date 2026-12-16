# ExpenseEase

ExpenseEase is a full-stack personal expense tracker built with Django, Django REST Framework, Bootstrap 5, JavaScript, Chart.js, and MySQL.

## Features

- Secure user registration, login, logout, and profile management
- User-isolated income and expense transactions
- Category and type validation
- Search, date, category, and transaction-type filters
- Dashboard totals and Chart.js visualizations
- REST APIs for profile, transactions, categories, dashboard, and reports
- Daily, weekly, monthly, and yearly reports
- CSV export
- Django Admin support
- Automated tests

## Requirements

- Python 3.14 (tested) or Python 3.12+
- Django 5.2
- MySQL 8+ for production

## Windows Setup

```powershell
cd C:\Users\ashok\OneDrive\Desktop\expensive_project
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/

## MySQL Setup

Create a database and user in MySQL, then update `.env`:

```text
USE_MYSQL=True
MYSQL_DATABASE=expenseease
MYSQL_USER=expenseease
MYSQL_PASSWORD=your-password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
```

Example MySQL commands:

```sql
CREATE DATABASE expenseease CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'expenseease'@'localhost' IDENTIFIED BY 'your-password';
GRANT ALL PRIVILEGES ON expenseease.* TO 'expenseease'@'localhost';
FLUSH PRIVILEGES;
```

Then run:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py test
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET/PATCH | `/api/accounts/profile/` | Get or update user profile |
| GET/POST | `/api/transactions/transactions/` | List or create transactions |
| GET/PUT/PATCH/DELETE | `/api/transactions/transactions/<id>/` | Manage one transaction |
| GET | `/api/transactions/categories/` | List categories |
| GET | `/api/dashboard/summary/` | Dashboard summary |
| GET | `/api/dashboard/monthly-report/?year=2026&month=12` | Monthly report |

All API endpoints require authentication. Session authentication is used in the browser and Postman can authenticate by logging in through the Django login page.

## Architecture

- `config/` contains project settings and root routing.
- `accounts/` handles registration, login, logout, profile views, and profile API.
- `transactions/` contains Category and Transaction models, forms, web views, REST APIs, reports, and CSV export.
- `dashboard/` calculates dashboard totals and produces dashboard/report API data.
- `templates/` contains reusable and page-specific HTML.
- `static/` contains the responsive CSS and JavaScript.

## Interview Questions and Answers

**Why Django?** Django provides authentication, ORM, migrations, admin, security, and rapid development in one framework.

**Why DecimalField for money?** Decimal values avoid binary floating-point rounding errors in financial calculations.

**How is user data isolated?** Every Transaction belongs to a user, and every queryset and API queryset filters by `request.user`.

**How are category/type combinations validated?** Both model `clean()`/`save()` logic and forms/serializers validate that categories match their transaction type.

**How are reports calculated?** Django ORM aggregates and filters actual database records, not hardcoded frontend values.

**How are credentials protected?** Secrets and database settings come from environment variables, and `.env` is excluded with `.gitignore`.

## Resume Description

**ExpenseEase – Personal Expense Tracker** | Django, Django REST Framework, MySQL, Bootstrap 5, Chart.js

- Built a responsive full-stack expense-management application with secure authentication, user-level data isolation, transaction CRUD, category filtering, reports, and CSV export.
- Developed REST APIs with DRF, session authentication, permissions, pagination, filtering, search, validation, and dashboard reporting.
- Added Decimal-based financial calculations, Django migrations, category seed data, responsive Chart.js dashboards, automated tests, and MySQL/deployment documentation.

## Testing

```powershell
python manage.py test
```

## Deployment

Set `DEBUG=False`, a strong `DJANGO_SECRET_KEY`, and deployment domain(s) in `ALLOWED_HOSTS`. Configure `USE_MYSQL=True` and MySQL environment variables. Run migrations and static collection:

```powershell
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```

Use Gunicorn or a Django-compatible platform, WhiteNoise for static files, HTTPS, and platform environment variables. Never commit `.env`.
