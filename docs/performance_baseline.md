# Performance Baseline Checklist

Use this checklist before and after backend/database optimizations.

## Baseline Command

- Run `python manage.py benchmark_pages --iterations 10`
- Optional SQL visibility: set `DJANGO_ENABLE_SQL_LOGGING=true`
- Optional debug toolbar: install package and set `DJANGO_ENABLE_DEBUG_TOOLBAR=true`

## Capture Metrics

- Query count (avg/max) for:
  - `/`
  - `/courses/`
  - `/admission/details/`
  - `/contact/`
- Response time (avg/p95)
- Slow query notes (copy SQL snippets if needed)

## Latest Snapshot

- Command: `python manage.py benchmark_pages --iterations 3`
- `/` -> queries avg=10.7 max=14 | latency avg=197.6ms p95=447.3ms
- `/courses/` -> queries avg=6.0 max=6 | latency avg=48.9ms p95=55.3ms
- `/admission/details/` -> queries avg=12.0 max=12 | latency avg=52.4ms p95=92.5ms
- `/contact/` -> queries avg=9.0 max=9 | latency avg=54.2ms p95=71.1ms

## Regression Rules

- No endpoint should regress in query count by more than 10% without justification.
- No endpoint should regress in average latency by more than 10% without justification.
- Functional behavior and template output must remain unchanged.
