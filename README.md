# CHARAMS COMPANY LIMITED website

A Django and PostgreSQL website for the Timber Store, Electrical Gadgets Store, Cold Store for meat products, and Plumbing Materials Store in Sunyani, Ghana. Each store has its own public page and shares the searchable catalogue and quotation workflow.

## Requirements

- Python 3.12 or 3.13 with pip and venv
- SQLite for the default local development setup
- PostgreSQL 14 or newer for production and PostgreSQL compatibility testing
- VS Code or another editor
- A Linux Django host for the documented Gunicorn deployment

## Run locally

The default `.env.example` uses SQLite locally, so no database server or password is needed for normal development. To test with PostgreSQL, set `DJANGO_DATABASE=postgresql`, then create a development role and database using a PostgreSQL administrator session. In `psql`, run the following commands and enter a development password when prompted.

```sql
CREATE ROLE charams LOGIN CREATEDB;
\password charams
CREATE DATABASE charams OWNER charams;
```

`CREATEDB` lets Django's test runner create its separate local test database. Use a role without that privilege in production.

Windows PowerShell, from the extracted project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
Copy-Item .env.example .env
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

For SQLite, leave `DJANGO_DATABASE=sqlite`; `SQLITE_PATH` may be left empty to use `db.sqlite3`. For PostgreSQL, set `DJANGO_DATABASE=postgresql` and `POSTGRES_PASSWORD` to the development role's password. Adjust `POSTGRES_HOST` and `POSTGRES_PORT` if needed. The example enables local debug mode and uses a development-only fallback key.

```bash
python manage.py check
python manage.py migrate
python manage.py seed_stores
python manage.py import_coldstore_inventory
python manage.py import_electrical_inventory
python manage.py import_plumbing_inventory
python manage.py createsuperuser
python manage.py runserver
```

Open [the local website](http://127.0.0.1:8000/) and [Django Admin](http://127.0.0.1:8000/admin/). The seed command creates the company profile and four stores. The three inventory commands add the owner-supplied Cold Store, Electrical Store and Plumbing Store lists without prices and mark availability for confirmation. Enter other verified stock, business information and contact details in Admin. Local pages use illustrative store photographs until approved photographs are uploaded.

Tests create and remove `test_charams` when the configured local database is named `charams`. Use development settings and credentials for the following commands.

```bash
python manage.py collectstatic --noinput
python manage.py makemigrations --check --dry-run
python manage.py test
```

## Project structure

| Path | Responsibility |
| --- | --- |
| `config/` | Django settings, routes, ASGI and WSGI |
| `core/` | Company profile, common pages, sitemap, shared image rules and management commands |
| `stores/` | Store and category data, admin and store imagery |
| `products/` | Catalogue, product details, gallery and filters |
| `enquiries/` | Multi-product quotations, staff review and submission throttling |
| `templates/` and `static/` | Server-rendered HTML, styles, JavaScript and illustrative images |
| `docs/` | Installation, reference, operations and verification guides |

## Documentation

- [Windows installation](docs/INSTALLATION_GUIDE.md)
- [Project architecture](docs/PROJECT_ARCHITECTURE.md)
- [Database design](docs/DATABASE_DESIGN.md)
- [Admin user guide](docs/ADMIN_USER_GUIDE.md)
- [Customer user guide](docs/USER_GUIDE.md)
- [URL and form reference](docs/API_AND_URL_REFERENCE.md)
- [Testing guide](docs/TESTING_GUIDE.md)
- [Production deployment](docs/DEPLOYMENT_GUIDE.md)
- [Maintenance and backup](docs/MAINTENANCE_AND_BACKUP.md)
- [Project completion report](docs/PROJECT_COMPLETION_REPORT.md)
- [Development checklist](docs/DEVELOPMENT_CHECKLIST.md)

## Troubleshooting

- **Connection refused**. Start PostgreSQL and check the host and port in `.env`.
- **Password authentication failed**. Update the PostgreSQL role password or the matching `.env` entry.
- **Permission denied to create database**. Use a dedicated local test role with `CREATEDB`.
- **Relation does not exist**. Run `python manage.py migrate`.
- **Store list is empty**. Run `python manage.py seed_stores` and check store visibility in Admin.
- **Products are missing**. Publish products and activate their categories and stores.
- **WhatsApp is missing**. Set and verify the international number in Company Information.
- **PowerShell blocks activation**. Use `.\.venv\Scripts\python.exe` in place of `python`.
- **Production requests redirect repeatedly**. Verify the HTTPS termination and trusted forwarded-protocol header before changing the Django settings.
