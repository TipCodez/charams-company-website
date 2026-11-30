# Windows installation guide

1. Install Python 3.12 from [Python for Windows](https://www.python.org/downloads/windows/). Enable the launcher during installation and confirm `py -3.12 --version` in PowerShell.
2. SQLite is included with Python and is the default local development database. PostgreSQL is required for production and optional PostgreSQL compatibility testing. To test with PostgreSQL, install [PostgreSQL for Windows](https://www.postgresql.org/download/windows/), keep a record of its administrator password and port, and connect to the `postgres` database in SQL Shell (psql).
3. For optional PostgreSQL testing, create a development role and database. Replace the prompted password with a password you can store securely.

   ```sql
   CREATE ROLE charams LOGIN CREATEDB;
   \password charams
   CREATE DATABASE charams OWNER charams;
   \q
   ```

4. Install [VS Code](https://code.visualstudio.com/). Extract the archive, open the `CHARAMS_WEBSITE` folder in VS Code and open **Terminal → New Terminal**. Run:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

   The first command creates an isolated Python environment. The second activates it. The third downloads project dependencies. The last copies the environment template. When activation is blocked, run the remaining Python commands with `.\.venv\Scripts\python.exe`.

5. Open `.env` in VS Code. Keep `DJANGO_DEBUG=1` and `DJANGO_DATABASE=sqlite` for normal local development. Leave `SQLITE_PATH` empty to use `db.sqlite3`. For PostgreSQL testing, change `DJANGO_DATABASE=postgresql`, set `POSTGRES_PASSWORD`, and verify the other `POSTGRES_*` values. Use quotes for values containing spaces or comment characters.
6. Create the tables, seed company data, create an admin and start the server.

   ```powershell
   python manage.py check
   python manage.py migrate
   python manage.py seed_stores
   python manage.py createsuperuser
   python manage.py runserver
   ```

   `migrate` applies checked-in schema changes. `seed_stores` creates the four stores and initial company profile. `createsuperuser` prompts for credentials. `runserver` starts Django's local development server. Open [the website](http://127.0.0.1:8000/) and [Admin](http://127.0.0.1:8000/admin/). Press Ctrl+C to stop the server.
