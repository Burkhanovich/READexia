from django.contrib import admin

from .models import ScrapeRun


@admin.register(ScrapeRun)
class ScrapeRunAdmin(admin.ModelAdmin):
    list_display = (
        "bookstore",
        "status",
        "items_found",
        "items_created",
        "items_updated",
        "started_at",
        "finished_at",
    )
    list_filter = ("status", "bookstore")
    date_hierarchy = "started_at"
