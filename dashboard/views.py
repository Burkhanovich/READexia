from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from analytics.models import AnalyticsEvent, OutboundClick
from ingestion.models import ScrapeRun


@login_required
def index(request):
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    today_events = AnalyticsEvent.objects.filter(created_at__gte=today_start)

    # Searches today
    searches_today = today_events.filter(event_type="search").count()

    # Top queries today
    top_queries = (
        today_events.filter(event_type="search")
        .exclude(search_query="")
        .values("search_query")
        .annotate(cnt=Count("id"))
        .order_by("-cnt")[:10]
    )

    # Top clicked books today
    top_clicked_books = (
        today_events.filter(event_type="outbound_click", book__isnull=False)
        .values("book__title", "book__slug")
        .annotate(cnt=Count("id"))
        .order_by("-cnt")[:10]
    )

    # Clicks per store today
    clicks_per_store = (
        OutboundClick.objects.filter(created_at__gte=today_start)
        .values("bookstore__name")
        .annotate(cnt=Count("id"))
        .order_by("-cnt")
    )

    # Last scraper runs
    recent_runs = ScrapeRun.objects.select_related("bookstore").order_by("-started_at")[:10]

    # Book views today
    book_views_today = today_events.filter(event_type="book_view").count()

    # Outbound clicks today
    outbound_today = today_events.filter(event_type="outbound_click").count()

    return render(
        request,
        "dashboard/index.html",
        {
            "searches_today": searches_today,
            "book_views_today": book_views_today,
            "outbound_today": outbound_today,
            "top_queries": top_queries,
            "top_clicked_books": top_clicked_books,
            "clicks_per_store": clicks_per_store,
            "recent_runs": recent_runs,
        },
    )
