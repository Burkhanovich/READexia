from rest_framework import serializers

from .models import Book, Bookstore, BookListing


class BookstoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bookstore
        fields = ["id", "name", "slug", "base_url", "logo_url", "is_active"]


class BookListingSerializer(serializers.ModelSerializer):
    bookstore_name = serializers.CharField(source="bookstore.name", read_only=True)
    bookstore_slug = serializers.CharField(source="bookstore.slug", read_only=True)
    has_discount = serializers.BooleanField(read_only=True)

    class Meta:
        model = BookListing
        fields = [
            "id",
            "bookstore",
            "bookstore_name",
            "bookstore_slug",
            "price_uzs",
            "original_price",
            "format",
            "availability",
            "product_url",
            "has_discount",
            "last_scraped_at",
        ]


class BookSerializer(serializers.ModelSerializer):
    cheapest_price = serializers.SerializerMethodField()
    store_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "authors",
            "isbn10",
            "isbn13",
            "description",
            "cover_image_url",
            "language",
            "published_year",
            "slug",
            "cheapest_price",
            "store_count",
        ]

    def get_cheapest_price(self, obj):
        listing = obj.cheapest_listing
        return str(listing.price_uzs) if listing else None


class BookDetailSerializer(BookSerializer):
    listings = BookListingSerializer(many=True, read_only=True)

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ["listings"]


class SearchResultSerializer(serializers.ModelSerializer):
    min_price = serializers.DecimalField(max_digits=12, decimal_places=0, read_only=True)
    num_stores = serializers.IntegerField(read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "authors",
            "isbn13",
            "cover_image_url",
            "slug",
            "min_price",
            "num_stores",
        ]
