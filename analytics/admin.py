from django.contrib import admin

from .models import (
    AnalyticsEvent,
    DailyBookStat,
    DailySearchStat,
    DailyStoreStat,
    OutboundClick,
)


@admin.register(AnalyticsEvent)
class AnalyticsEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "session_id", "search_query", "book", "created_at")
    list_filter = ("event_type", "device_type", "created_at")
    search_fields = ("search_query", "session_id")
    date_hierarchy = "created_at"
    raw_id_fields = ("user", "book", "bookstore", "listing")


@admin.register(OutboundClick)
class OutboundClickAdmin(admin.ModelAdmin):
    list_display = ("bookstore", "book", "price_at_click", "created_at")
    list_filter = ("bookstore", "created_at")
    date_hierarchy = "created_at"
    raw_id_fields = ("user", "book", "bookstore", "listing")


@admin.register(DailySearchStat)
class DailySearchStatAdmin(admin.ModelAdmin):
    list_display = ("date", "query", "count")
    list_filter = ("date",)


@admin.register(DailyBookStat)
class DailyBookStatAdmin(admin.ModelAdmin):
    list_display = ("date", "book", "views", "clicks", "min_price")
    list_filter = ("date",)
    raw_id_fields = ("book",)


@admin.register(DailyStoreStat)
class DailyStoreStatAdmin(admin.ModelAdmin):
    list_display = ("date", "bookstore", "clicks", "listings_count")
    list_filter = ("date", "bookstore")
