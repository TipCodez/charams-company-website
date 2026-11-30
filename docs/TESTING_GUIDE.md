# Testing guide

The default local configuration uses SQLite, and Django creates a separate in-memory test database. Before release, also run the suite with `DJANGO_DATABASE=postgresql` and a local PostgreSQL role with `CREATEDB`. Use only disposable validation credentials and data.

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py test --verbosity 2
```

The automated suite covers store seed idempotency, public routes, published product retrieval, hidden catalogue entries, search, filters, sort, pagination, invalid product pricing, image validation and fallback, and WhatsApp URL encoding. It also covers multi-item quotations, preselection, duplicate lines, snapshots, reference uniqueness, CSRF, throttling, permissions and admin status updates.

With a disposable dev database, add two clearly named sample products in separate stores. On desktop and a narrow viewport, check the menu, slideshow, store links, filtering, product images and quotation form. Submit both products with valid contact details and confirm the reference appears. Open Admin, find the quotation, confirm the item units and update its status. Upload a product image and verify its public page. Repeat with company-approved contact details after those are supplied.

Run `python manage.py check --deploy --fail-level WARNING` with production settings. See the deployment guide for HTTPS and HSTS configuration. Keep real customer details out of development tests.
