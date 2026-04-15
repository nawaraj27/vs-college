# Production Database Runbook

## Recommended Database

- Development: SQLite (current default)
- Production: PostgreSQL

## Environment Variables

- `DJANGO_ENV=production`
- `DJANGO_DEBUG=false`
- `DJANGO_ALLOWED_HOSTS=example.com,www.example.com`
- `DJANGO_DB_ENGINE=django.db.backends.postgresql`
- `DJANGO_DB_NAME=<db_name>`
- `DJANGO_DB_USER=<db_user>`
- `DJANGO_DB_PASSWORD=<db_password>`
- `DJANGO_DB_HOST=<db_host>`
- `DJANGO_DB_PORT=5432`
- `DJANGO_DB_CONN_MAX_AGE=120`

## Deployment Sequence

1. Back up current database.
2. Deploy code and dependencies.
3. Run `python manage.py migrate`.
4. Run health checks on `/`, `/courses/`, `/admission/details/`, `/contact/`.
5. Run `python manage.py benchmark_pages --iterations 10` and compare against baseline.

## Rollback Basics

1. Restore previous app release.
2. Restore database backup if schema migration requires rollback.
3. Re-run smoke tests and check logs for request/DB errors.
