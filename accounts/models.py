from django.conf import settings
from django.db import models


class Wishlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wishlists"
    )
    book = models.ForeignKey(
        "catalog.Book", on_delete=models.CASCADE, related_name="wishlisted_by"
    )
    target_price = models.DecimalField(
        max_digits=12, decimal_places=0, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "book")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} — {self.book.title}"


class PriceAlert(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="price_alerts"
    )
    book = models.ForeignKey(
        "catalog.Book", on_delete=models.CASCADE, related_name="price_alerts"
    )
    target_price = models.DecimalField(max_digits=12, decimal_places=0)
    is_active = models.BooleanField(default=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    clicked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Alert: {self.book.title} <= {self.target_price} UZS for {self.user.username}"
