# READexia — Book Price Comparison Platform

> "Aviasales for books" — compare book prices across Uzbekistan's bookstores.

READexia aggregates book listings from online bookstores and helps readers find the cheapest price. We do **not** sell books; we redirect users to stores.

## Tech Stack

- **Backend:** Django 5.1, Django REST Framework, PostgreSQL, Redis
- **Background jobs:** Celery + Celery Beat (Redis broker)
- **Frontend:** Django Templates (SSR) + Bootstrap 5 CDN
- **Infrastructure:** Docker + docker-compose

## Quick Start (Docker)

```bash
# 1. Clone and enter the project
cd READexia

# 2. Copy env file (defaults work for Docker)
cp .env.example .env

# 3. Build and start all services
docker-compose up --build -d

# 4. Run migrations
docker-compose exec web python manage.py migrate

# 5. Create a superuser (for admin + dashboard)
docker-compose exec web python manage.py createsuperuser

# 6. Seed initial data (bookstores + stub books)
docker-compose exec web python manage.py seed

# 7. Open the site
#    Home:       http://localhost:8000
#    Admin:      http://localhost:8000/admin/
#    Dashboard:  http://localhost:8000/dashboard/
#    API:        http://localhost:8000/api/v1/search/?q=python
```

## Quick Start (Local / No Docker)

```bash
# Requires: Python 3.12+, PostgreSQL, Redis running locally

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Update .env with local DB/Redis settings (DB_HOST=localhost, REDIS_URL=redis://localhost:6379/0)

python manage.py migrate
python manage.py createsuperuser
python manage.py seed
python manage.py runserver

# In separate terminals:
celery -A readexia worker -l info
celery -A readexia beat -l info
```

## Project Structure

```
READexia/
├── readexia/           # Django project config
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── catalog/            # Books, bookstores, listings
│   ├── models.py       # Book, Bookstore, BookListing
│   ├── views.py        # MVT views (home, search, detail, outbound)
│   ├── api_views.py    # DRF API views
│   ├── serializers.py  # DRF serializers
│   ├── urls.py         # Frontend URL routes
│   └── api_urls.py     # API URL routes
├── analytics/          # Event logging, daily stats
│   ├── models.py       # AnalyticsEvent, OutboundClick, Daily*Stat
│   └── middleware.py   # Anonymous session_id cookie
├── accounts/           # User accounts, wishlists, price alerts
│   ├── models.py       # Wishlist, PriceAlert
│   └── views.py        # Auth, wishlist, alert views
├── ingestion/          # Scraper framework + Celery tasks
│   ├── scrapers/
│   │   ├── base.py     # BaseScraper abstract class
│   │   └── asaxiy.py   # Asaxiy.uz adapter (stub + live)
│   └── tasks.py        # catalog_sync, daily_aggregation
├── dashboard/          # Executive analytics dashboard
├── templates/          # Django templates (Bootstrap 5)
├── static/             # Static assets
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Frontend Pages

| URL | Description |
|-----|-------------|
| `/` | Home page with search bar + recent books |
| `/search/?q=...` | Search results |
| `/book/<slug>/` | Book detail with price comparison table |
| `/out/<listing_id>/` | Outbound redirect (logs click, redirects to store) |
| `/accounts/login/` | Login |
| `/accounts/register/` | Register |
| `/accounts/wishlist/` | User wishlist |
| `/accounts/alerts/` | User price alerts |
| `/dashboard/` | Analytics dashboard (staff only) |

## REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/search/?q=...` | GET | Search books |
| `/api/v1/books/<id>/` | GET | Book detail + listings |
| `/api/v1/books/<id>/listings/` | GET | Listings for a book |
| `/api/v1/stores/` | GET | List active bookstores |
| `/api/v1/out/<listing_id>/` | GET | Log click, return redirect URL |

## Adding a New Bookstore Scraper

1. Create `ingestion/scrapers/mystore.py`
2. Subclass `BaseScraper` and implement `store_slug` + `scrape()`
3. Register in `ingestion/scrapers/__init__.py` `SCRAPER_REGISTRY`
4. Add the `Bookstore` record (via admin or `seed` command)

## Background Jobs

| Task | Schedule | Purpose |
|------|----------|---------|
| `catalog_sync` | Every 6 hours | Scrape all active stores, upsert listings |
| `daily_aggregation` | 2:30 AM daily | Aggregate events into daily stat tables |
