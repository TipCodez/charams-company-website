# Deployment guide

Use a Django-compatible hosting platform with PostgreSQL and persistent media storage, or a Linux server with PostgreSQL, Gunicorn and a TLS reverse proxy. Validate the chosen environment in staging before public launch. Domain, hosting and TLS specifics depend on the provider.

| Environment variable | Production value |
| --- | --- |
| `DJANGO_DEBUG` | `0` |
| `DJANGO_SECRET_KEY` | Unique generated high-entropy key. Render's generated 256-bit value is supported. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated approved hostnames |
| `DJANGO_SITE_URL` | Canonical HTTPS origin using an approved hostname |
| `DJANGO_DATABASE` | `postgresql` (SQLite is intentionally rejected when `DJANGO_DEBUG=0`) |
| `DATABASE_URL` | Neon pooled PostgreSQL connection string. Store it only in Render's secret environment settings; never commit it. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Approved HTTPS origins if cross-origin submissions are required |
| `DJANGO_TRUST_PROXY` | `1` only when a trusted, inaccessible-to-bypass proxy strips and resets the forwarded scheme and client IP headers |
| `DJANGO_HSTS_SECONDS` | Start with a short duration after validating HTTPS, then increase according to the domain's HSTS policy |
| `DJANGO_HSTS_INCLUDE_SUBDOMAINS`, `DJANGO_HSTS_PRELOAD` | Opt in only once the domain and its subdomains qualify. Django reports W005 and W021 while these are off. Document the domain policy if the warnings remain. |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | Optional individual credentials when `DATABASE_URL` is not set. Use a dedicated role without test database creation privilege. |
| `POSTGRES_SSLMODE` | Defaults to `require`. Prefer `verify-full` for remote PostgreSQL where the provider supports certificate validation and supplies a trust root such as through `PGSSLROOTCERT`. |
| `DJANGO_MEDIA_ROOT` | Persistent, backed-up directory mounted by Django and the media-serving layer |

Generate a secret key privately using `python -c "import secrets; print(secrets.token_urlsafe(64))"`. Store it with other credentials in the hosting environment's secret store. Keep the database private to the application network. Provision a schema owned by the Django migration role or run migrations using a separately authorized role.

For the Render preview, create a Neon project, copy its pooled connection string, and enter it as `DATABASE_URL` when Render prompts while applying `render.yaml`. The Blueprint deliberately declares this value with `sync: false`, so the database password is never stored in GitHub. The build applies migrations and imports the verified catalogues into Neon.

```bash
python -m pip install -r requirements.txt
python manage.py check --deploy --fail-level WARNING
python manage.py migrate
python manage.py seed_stores
python manage.py collectstatic --noinput
python manage.py createsuperuser
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --access-logfile - --error-logfile -
```

On a managed platform, bind Gunicorn to the platform-provided interface/port. Run migrations once in the release step. Run Gunicorn under a non-root service account with restarts and log rotation. With reverse proxy TLS termination, send the correct host header and overwrite the forwarding headers. For example, inside the HTTPS Nginx server for a directly connected proxy:

```nginx
client_max_body_size 24m;
location / {
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_pass http://127.0.0.1:8000;
}
location /media/ {
    alias /srv/charams/media/;
    add_header X-Content-Type-Options nosniff;
    add_header Content-Security-Policy "default-src 'none'; sandbox";
    autoindex off;
}
```

Set the media alias and mount to the same path. WhiteNoise serves fingerprinted, compressed static files. Configure the platform's media mapping or a dedicated web server for user-uploaded images. Keep executable handlers and directory browsing disabled under that path. With multiple application instances, use shared persistent media or integrate a supported Django storage backend. The deployment also requires DNS pointing to the host, a valid renewable TLS certificate, HTTP-to-HTTPS redirection and restrictions on direct app access.

Before launch, verify domain and TLS, admin sign-in, product uploads, public catalogue, quotation submission, WhatsApp links, backups and restoration. Collect application and proxy logs, monitor response errors and uptime, and restrict log access. Schedule the cleanup and backup steps in the maintenance guide. Django's production checklist provides additional deployment details. [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
