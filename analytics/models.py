from django.conf import settings
from django.db import models


class AnalyticsEvent(models.Model):
    EVENT_TYPES = [
        ("search", "Search"),
        ("book_view", "Book View"),
        ("outbound_click", "Outbound Click"),
        ("wishlist_add", "Wishlist Add"),
        ("alert_create", "Alert Create"),
    ]
    DEVICE_TYPES = [
        ("desktop", "Desktop"),
        ("mobile", "Mobile"),
        ("tablet", "Tablet"),
        ("api", "API"),
    ]

    event_type = models.CharField(max_length=30, choices=EVENT_TYPES, db_index=True)
    session_id = models.CharField(max_length=64, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    book = models.ForeignKey(
        "catalog.Book", null=True, blank=True, on_delete=models.SET_NULL
    )
    bookstore = models.ForeignKey(
        "catalog.Bookstore", null=True, blank=True, on_delete=models.SET_NULL
    )
    listing = models.ForeignKey(
        "catalog.BookListing", null=True, blank=True, on_delete=models.SET_NULL
    )
    search_query = models.CharField(max_length=500, blank=True)
    price_at_event = models.DecimalField(
        max_digits=12, decimal_places=0, null=True, blank=True
    )
    referrer = models.URLField(max_length=1000, blank=True)
    device_type = models.CharField(
        max_length=10, choices=DEVICE_TYPES, default="desktop"
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["event_type", "created_at"]),
        ]

    def __str__(self):
        return f"{self.event_type} @ {self.created_at:%Y-%m-%d %H:%M}"


class OutboundClick(models.Model):
    session_id = models.CharField(max_length=64, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE)
    bookstore = models.ForeignKey("catalog.Bookstore", on_delete=models.CASCADE)
    listing = models.ForeignKey("catalog.BookListing", on_delete=models.CASCADE)
    price_at_click = models.DecimalField(max_digits=12, decimal_places=0)
    click_url = models.URLField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Click -> {self.bookstore.name} @ {self.created_at:%Y-%m-%d %H:%M}"


class DailySearchStat(models.Model):
    date = models.DateField(db_index=True)
    query = models.CharField(max_length=500)
    count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("date", "query")
        ordering = ["-date", "-count"]

    def __str__(self):
        return f"{self.date} | '{self.query}' x{self.count}"


class DailyBookStat(models.Model):
    date = models.DateField(db_index=True)
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE)
    views = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    min_price = models.DecimalField(
        max_digits=12, decimal_places=0, null=True, blank=True
    )

    class Meta:
        unique_together = ("date", "book")
        ordering = ["-date", "-views"]

    def __str__(self):
        return f"{self.date} | {self.book} — views:{self.views} clicks:{self.clicks}"


class DailyStoreStat(models.Model):
    date = models.DateField(db_index=True)
    bookstore = models.ForeignKey("catalog.Bookstore", on_delete=models.CASCADE)
    clicks = models.PositiveIntegerField(default=0)
    listings_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("date", "bookstore")
        ordering = ["-date", "-clicks"]

    def __str__(self):
        return f"{self.date} | {self.bookstore} — clicks:{self.clicks}"
