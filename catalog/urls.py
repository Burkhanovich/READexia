from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.home, name="home"),
    path("search/", views.search, name="search"),
    path("categories/", views.category_list, name="category_list"),
    path("category/<slug:slug>/", views.category_detail, name="category_detail"),
    path("stores/", views.bookstore_list, name="bookstore_list"),
    path("store/<slug:slug>/", views.bookstore_detail, name="bookstore_detail"),
    path("book/<slug:slug>/", views.book_detail, name="book_detail"),
    path("out/<int:listing_id>/", views.outbound_redirect, name="outbound"),
]
