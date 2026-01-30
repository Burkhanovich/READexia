from django.urls import path

from . import api_views

urlpatterns = [
    path("search/", api_views.SearchAPIView.as_view(), name="api-search"),
    path("books/<int:pk>/", api_views.BookDetailAPIView.as_view(), name="api-book-detail"),
    path(
        "books/<int:pk>/listings/",
        api_views.BookListingsAPIView.as_view(),
        name="api-book-listings",
    ),
    path("stores/", api_views.BookstoreListAPIView.as_view(), name="api-stores"),
    path("out/<int:listing_id>/", api_views.outbound_api, name="api-outbound"),
]
