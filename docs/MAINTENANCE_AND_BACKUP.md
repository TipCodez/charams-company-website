# Maintenance and backup

Schedule encrypted PostgreSQL and media backups with access limited to authorized staff. Use the connection details and secure credential method provided by the database operator, such as a configured PostgreSQL service. Export data and copy the matching media files. Keep a separate copy from the live host.

```bash
pg_dump --dbname=service=charams-production --format=custom --file=charams.backup
tar -czf charams-media.tar.gz -C /srv/charams media
```

To verify recovery, provision an empty restore database and a separate media directory. Point the staging environment at both. Restore the files and then verify admin access, product photos, store pages, quote history and current migration status.

```bash
pg_restore --dbname=service=charams-restore --exit-on-error --no-owner charams.backup
tar -xzf charams-media.tar.gz -C /srv/charams-restore
python manage.py showmigrations
python manage.py check
```

Use a restore role with permissions on the empty target schema. Avoid restoring over a live production database. Update dependencies in a development environment, review advisories, run the test suite and apply migrations in staging first. Back up production database and media before applying releases. Retain the previous application build and document the database rollback or recovery steps for each schema change.

Use Admin to keep availability, prices, images and descriptions current. Product photo records store relative paths. Replacing or deleting records may leave old files on disk. Before removing them, take a backup and compare stored paths against all current media references. Restrict access to customer-data backups and review staff permissions regularly.

Run `python manage.py prune_quote_throttle` daily to remove rate-limit rows older than one day, and `python manage.py clearsessions` to prune expired sessions. Monitor storage usage, database backups, TLS renewal, failed requests and elevated quotation rate-limit responses.
