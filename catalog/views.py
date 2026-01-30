from django.db.models import Min, Count, Q
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.cache import cache_page
from django.core.paginator import Paginator

from .models import Book, BookListing, Category, Bookstore
from analytics.models import AnalyticsEvent, OutboundClick


def home(request):
    categories = Category.objects.annotate(
        book_count=Count('books')
    ).filter(book_count__gt=0).order_by('order')[:8]

    popular_books = (
        Book.objects.select_related('category').annotate(
            min_price=Min(
                "listings__price_uzs",
                filter=Q(listings__availability="in_stock"),
            ),
            num_stores=Count(
                "listings__bookstore",
                filter=Q(listings__availability="in_stock"),
                distinct=True,
            ),
        )
        .filter(num_stores__gt=0)
        .order_by("-updated_at")[:12]
    )

    bookstores = Bookstore.objects.filter(is_active=True)[:6]

    return render(request, "catalog/home.html", {
        "popular_books": popular_books,
        "categories": categories,
        "bookstores": bookstores,
    })


def search(request):
    query = request.GET.get("q", "").strip()
    books = Book.objects.none()

    if query:
        # Log search event
        AnalyticsEvent.objects.create(
            event_type="search",
            session_id=request.session_id,
            user=request.user if request.user.is_authenticated else None,
            search_query=query,
            referrer=request.META.get("HTTP_REFERER", ""),
            device_type=_get_device_type(request),
        )

        books = (
            Book.objects.filter(
                Q(title__icontains=query)
                | Q(authors__icontains=query)
                | Q(isbn13__icontains=query)
                | Q(isbn10__icontains=query)
            )
            .annotate(
                min_price=Min(
                    "listings__price_uzs",
                    filter=Q(listings__availability="in_stock"),
                ),
                num_stores=Count(
                    "listings__bookstore",
                    filter=Q(listings__availability="in_stock"),
                    distinct=True,
                ),
            )
            .order_by("-num_stores", "min_price")
        )

    return render(
        request, "catalog/search_results.html", {"books": books, "query": query}
    )


def book_detail(request, slug):
    book = get_object_or_404(Book, slug=slug)
    listings = book.listings.filter(availability="in_stock").select_related("bookstore").order_by("price_uzs")

    # Log book view event
    AnalyticsEvent.objects.create(
        event_type="book_view",
        session_id=request.session_id,
        user=request.user if request.user.is_authenticated else None,
        book=book,
        referrer=request.META.get("HTTP_REFERER", ""),
        device_type=_get_device_type(request),
    )

    user_wishlist_ids = set()
    if request.user.is_authenticated:
        user_wishlist_ids = set(
            request.user.wishlists.values_list("book_id", flat=True)
        )

    return render(
        request,
        "catalog/book_detail.html",
        {
            "book": book,
            "listings": listings,
            "in_wishlist": book.id in user_wishlist_ids,
        },
    )


def outbound_redirect(request, listing_id):
    listing = get_object_or_404(
        BookListing.objects.select_related("book", "bookstore"), pk=listing_id
    )

    # Log outbound click
    OutboundClick.objects.create(
        session_id=request.session_id,
        user=request.user if request.user.is_authenticated else None,
        book=listing.book,
        bookstore=listing.bookstore,
        listing=listing,
        price_at_click=listing.price_uzs,
        click_url=listing.product_url,
    )

    # Also log as analytics event
    AnalyticsEvent.objects.create(
        event_type="outbound_click",
        session_id=request.session_id,
        user=request.user if request.user.is_authenticated else None,
        book=listing.book,
        bookstore=listing.bookstore,
        listing=listing,
        price_at_event=listing.price_uzs,
        referrer=request.META.get("HTTP_REFERER", ""),
        device_type=_get_device_type(request),
    )

    return redirect(listing.product_url)


def _get_device_type(request):
    ua = request.META.get("HTTP_USER_AGENT", "").lower()
    if "mobile" in ua or "android" in ua:
        return "mobile"
    if "tablet" in ua or "ipad" in ua:
        return "tablet"
    return "desktop"


def category_list(request):
    categories = Category.objects.annotate(
        book_count=Count('books')
    ).order_by('order')
    return render(request, "catalog/category_list.html", {"categories": categories})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)

    books = (
        Book.objects.filter(category=category)
        .select_related('category')
        .annotate(
            min_price=Min(
                "listings__price_uzs",
                filter=Q(listings__availability="in_stock"),
            ),
            num_stores=Count(
                "listings__bookstore",
                filter=Q(listings__availability="in_stock"),
                distinct=True,
            ),
        )
        .order_by("-rating", "-updated_at")
    )

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "catalog/category_detail.html", {
        "category": category,
        "books": page_obj,
        "page_obj": page_obj,
    })


def bookstore_list(request):
    bookstores = Bookstore.objects.filter(is_active=True).annotate(
        book_count=Count('listings__book', distinct=True)
    ).order_by('name')
    return render(request, "catalog/bookstore_list.html", {"bookstores": bookstores})


def bookstore_detail(request, slug):
    bookstore = get_object_or_404(Bookstore, slug=slug, is_active=True)

    books = (
        Book.objects.filter(listings__bookstore=bookstore, listings__availability="in_stock")
        .distinct()
        .select_related('category')
        .annotate(
            store_price=Min(
                "listings__price_uzs",
                filter=Q(listings__bookstore=bookstore, listings__availability="in_stock"),
            ),
        )
        .order_by("store_price")
    )

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "catalog/bookstore_detail.html", {
        "bookstore": bookstore,
        "books": page_obj,
        "page_obj": page_obj,
    })
