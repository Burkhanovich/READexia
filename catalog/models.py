from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=200)
    name_uz = models.CharField(max_length=200, blank=True)
    name_ru = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(max_length=200, unique=True)
    icon = models.CharField(max_length=50, default="bi-book")
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True, related_name='children'
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Bookstore(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    base_url = models.URLField()
    logo_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Book(models.Model):
    title = models.CharField(max_length=500)
    authors = models.CharField(max_length=500, blank=True)
    isbn10 = models.CharField(max_length=10, blank=True, db_index=True)
    isbn13 = models.CharField(max_length=13, blank=True, db_index=True)
    description = models.TextField(blank=True)
    cover_image_url = models.URLField(blank=True)
    language = models.CharField(max_length=50, blank=True)
    published_year = models.PositiveIntegerField(null=True, blank=True)
    slug = models.SlugField(max_length=500, unique=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='books'
    )
    publisher = models.CharField(max_length=300, blank=True)
    pages = models.PositiveIntegerField(null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:480]
            slug = base_slug
            counter = 1
            while Book.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def cheapest_listing(self):
        return (
            self.listings.filter(availability="in_stock")
            .order_by("price_uzs")
            .first()
        )

    @property
    def store_count(self):
        return (
            self.listings.filter(availability="in_stock")
            .values("bookstore")
            .distinct()
            .count()
        )


class BookListing(models.Model):
    FORMAT_CHOICES = [
        ("paperback", "Paperback"),
        ("hardcover", "Hardcover"),
        ("ebook", "E-Book"),
        ("audiobook", "Audiobook"),
        ("other", "Other"),
    ]
    AVAILABILITY_CHOICES = [
        ("in_stock", "In Stock"),
        ("out_of_stock", "Out of Stock"),
        ("preorder", "Pre-order"),
        ("unknown", "Unknown"),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="listings")
    bookstore = models.ForeignKey(
        Bookstore, on_delete=models.CASCADE, related_name="listings"
    )
    price_uzs = models.DecimalField(max_digits=12, decimal_places=0)
    original_price = models.DecimalField(
        max_digits=12, decimal_places=0, null=True, blank=True
    )
    format = models.CharField(max_length=20, choices=FORMAT_CHOICES, default="paperback")
    availability = models.CharField(
        max_length=20, choices=AVAILABILITY_CHOICES, default="in_stock"
    )
    product_url = models.URLField(max_length=1000)
    last_scraped_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("book", "bookstore", "format")
        ordering = ["price_uzs"]

    def __str__(self):
        return f"{self.book.title} @ {self.bookstore.name} - {self.price_uzs} UZS"

    @property
    def has_discount(self):
        return self.original_price and self.original_price > self.price_uzs
