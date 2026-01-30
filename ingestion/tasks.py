import logging
from datetime import date, timedelta

from celery import shared_task
from django.core.cache import cache
from django.db.models import Count, Min, Q
from django.utils import timezone
from django.utils.text import slugify

from catalog.models import Book, BookListing, Bookstore
from analytics.models import (
    AnalyticsEvent,
    DailyBookStat,
    DailySearchStat,
    DailyStoreStat,
    OutboundClick,
)
from ingestion.models import ScrapeRun
from ingestion.scrapers import get_scraper

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=2)
def catalog_sync(self):
    """
    Main scraping job. Iterates over active bookstores, runs the
    appropriate scraper, and upserts Book + BookListing records.
    """
    stores = Bookstore.objects.filter(is_active=True)
    for store in stores:
        run = ScrapeRun.objects.create(bookstore=store, status="running")
        try:
            scraper = get_scraper(store.slug)
            items = scraper.scrape()
            created = 0
            updated = 0

            for item in items:
                book = _get_or_create_book(item)
                listing, was_created = BookListing.objects.update_or_create(
                    book=book,
                    bookstore=store,
                    format=item.format,
                    defaults={
                        "price_uzs": item.price_uzs,
                        "original_price": item.original_price,
                        "availability": item.availability,
                        "product_url": item.product_url,
                        "last_scraped_at": timezone.now(),
                    },
                )
                if was_created:
                    created += 1
                else:
                    updated += 1

            run.status = "success"
            run.items_found = len(items)
            run.items_created = created
            run.items_updated = updated
            run.finished_at = timezone.now()
            run.save()

            # Invalidate caches after scrape (safe for any cache backend)
            try:
                cache.clear()
            except Exception:
                pass  # Local memory cache or Redis not available
            logger.info(
                f"[{store.slug}] Sync OK: {len(items)} found, "
                f"{created} created, {updated} updated"
            )

        except Exception as exc:
            run.status = "failed"
            run.error_message = str(exc)
            run.finished_at = timezone.now()
            run.save()
            logger.exception(f"[{store.slug}] Sync FAILED")
            raise self.retry(exc=exc, countdown=300)


def _get_or_create_book(item):
    """Find existing book by ISBN or title+author, or create a new one."""
    book = None

    if item.isbn13:
        book = Book.objects.filter(isbn13=item.isbn13).first()
    if not book and item.isbn10:
        book = Book.objects.filter(isbn10=item.isbn10).first()
    if not book:
        book = Book.objects.filter(
            title__iexact=item.title, authors__iexact=item.authors
        ).first()

    if book:
        # Update fields if richer data is available
        changed = False
        if item.description and not book.description:
            book.description = item.description
            changed = True
        if item.cover_image_url and not book.cover_image_url:
            book.cover_image_url = item.cover_image_url
            changed = True
        if item.published_year and not book.published_year:
            book.published_year = item.published_year
            changed = True
        if changed:
            book.save()
        return book

    # Create new book
    base_slug = slugify(item.title)[:480] or "book"
    slug = base_slug
    counter = 1
    while Book.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return Book.objects.create(
        title=item.title,
        authors=item.authors,
        isbn13=item.isbn13,
        isbn10=item.isbn10,
        description=item.description,
        cover_image_url=item.cover_image_url,
        language=item.language,
        published_year=item.published_year,
        slug=slug,
    )


@shared_task
def daily_aggregation():
    """
    Nightly job that aggregates analytics events from yesterday
    into DailySearchStat, DailyBookStat, and DailyStoreStat.
    """
    yesterday = date.today() - timedelta(days=1)
    start = timezone.make_aware(
        timezone.datetime.combine(yesterday, timezone.datetime.min.time())
    )
    end = start + timedelta(days=1)

    events = AnalyticsEvent.objects.filter(created_at__gte=start, created_at__lt=end)

    # --- Search stats ---
    search_events = (
        events.filter(event_type="search")
        .exclude(search_query="")
        .values("search_query")
        .annotate(cnt=Count("id"))
    )
    for row in search_events:
        DailySearchStat.objects.update_or_create(
            date=yesterday,
            query=row["search_query"][:500],
            defaults={"count": row["cnt"]},
        )

    # --- Book stats ---
    book_views = (
        events.filter(event_type="book_view", book__isnull=False)
        .values("book_id")
        .annotate(cnt=Count("id"))
    )
    book_clicks = (
        events.filter(event_type="outbound_click", book__isnull=False)
        .values("book_id")
        .annotate(cnt=Count("id"))
    )
    click_map = {r["book_id"]: r["cnt"] for r in book_clicks}

    for row in book_views:
        bid = row["book_id"]
        min_price = (
            BookListing.objects.filter(book_id=bid, availability="in_stock")
            .aggregate(mp=Min("price_uzs"))
            .get("mp")
        )
        DailyBookStat.objects.update_or_create(
            date=yesterday,
            book_id=bid,
            defaults={
                "views": row["cnt"],
                "clicks": click_map.get(bid, 0),
                "min_price": min_price,
            },
        )

    # --- Store stats ---
    store_clicks = (
        events.filter(event_type="outbound_click", bookstore__isnull=False)
        .values("bookstore_id")
        .annotate(cnt=Count("id"))
    )
    for row in store_clicks:
        sid = row["bookstore_id"]
        listing_count = BookListing.objects.filter(
            bookstore_id=sid, availability="in_stock"
        ).count()
        DailyStoreStat.objects.update_or_create(
            date=yesterday,
            bookstore_id=sid,
            defaults={
                "clicks": row["cnt"],
                "listings_count": listing_count,
            },
        )

    logger.info(f"Daily aggregation for {yesterday} completed.")
