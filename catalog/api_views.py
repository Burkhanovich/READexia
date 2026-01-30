from django.db.models import Min, Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Book, Bookstore, BookListing
from .serializers import (
    BookDetailSerializer,
    BookListingSerializer,
    BookstoreSerializer,
    SearchResultSerializer,
)
from analytics.models import AnalyticsEvent, OutboundClick


class SearchAPIView(generics.ListAPIView):
    serializer_class = SearchResultSerializer

    def get_queryset(self):
        query = self.request.query_params.get("q", "").strip()
        if not query:
            return Book.objects.none()

        # Log search event
        AnalyticsEvent.objects.create(
            event_type="search",
            session_id=getattr(self.request, "session_id", "api"),
            search_query=query,
            device_type="api",
        )

        return (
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


class BookDetailAPIView(generics.RetrieveAPIView):
    serializer_class = BookDetailSerializer
    queryset = Book.objects.prefetch_related("listings__bookstore")
    lookup_field = "pk"


class BookListingsAPIView(generics.ListAPIView):
    serializer_class = BookListingSerializer

    def get_queryset(self):
        book_id = self.kwargs["pk"]
        return (
            BookListing.objects.filter(book_id=book_id, availability="in_stock")
            .select_related("bookstore")
            .order_by("price_uzs")
        )


class BookstoreListAPIView(generics.ListAPIView):
    serializer_class = BookstoreSerializer
    queryset = Bookstore.objects.filter(is_active=True)


@api_view(["GET"])
def outbound_api(request, listing_id):
    listing = get_object_or_404(
        BookListing.objects.select_related("book", "bookstore"), pk=listing_id
    )

    session_id = getattr(request, "session_id", "api")

    OutboundClick.objects.create(
        session_id=session_id,
        book=listing.book,
        bookstore=listing.bookstore,
        listing=listing,
        price_at_click=listing.price_uzs,
        click_url=listing.product_url,
    )

    AnalyticsEvent.objects.create(
        event_type="outbound_click",
        session_id=session_id,
        book=listing.book,
        bookstore=listing.bookstore,
        listing=listing,
        price_at_event=listing.price_uzs,
        device_type="api",
    )

    return Response(
        {"redirect_url": listing.product_url},
        status=status.HTTP_200_OK,
    )
