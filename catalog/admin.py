from django.contrib import admin

from .models import Book, Bookstore, BookListing


@admin.register(Bookstore)
class BookstoreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "base_url", "is_active")
    list_filter = ("is_active",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "authors", "isbn13", "language", "published_year")
    search_fields = ("title", "authors", "isbn13", "isbn10")
    list_filter = ("language",)
    prepopulated_fields = {"slug": ("title",)}


@admin.register(BookListing)
class BookListingAdmin(admin.ModelAdmin):
    list_display = (
        "book",
        "bookstore",
        "price_uzs",
        "format",
        "availability",
        "last_scraped_at",
    )
    list_filter = ("bookstore", "format", "availability")
    search_fields = ("book__title",)
    raw_id_fields = ("book", "bookstore")
