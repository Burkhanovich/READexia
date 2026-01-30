from django.contrib import admin

from .models import PriceAlert, Wishlist


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "target_price", "created_at")
    raw_id_fields = ("user", "book")


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "target_price", "is_active", "triggered_at", "created_at")
    list_filter = ("is_active",)
    raw_id_fields = ("user", "book")
