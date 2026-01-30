from django.db import models


class ScrapeRun(models.Model):
    STATUS_CHOICES = [
        ("running", "Running"),
        ("success", "Success"),
        ("failed", "Failed"),
    ]

    bookstore = models.ForeignKey(
        "catalog.Bookstore", on_delete=models.CASCADE, related_name="scrape_runs"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="running")
    items_found = models.PositiveIntegerField(default=0)
    items_updated = models.PositiveIntegerField(default=0)
    items_created = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.bookstore.name} — {self.status} @ {self.started_at:%Y-%m-%d %H:%M}"
