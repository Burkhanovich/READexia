from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="accounts/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    # Wishlist
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/add/<int:book_id>/", views.wishlist_add, name="wishlist_add"),
    path("wishlist/remove/<int:book_id>/", views.wishlist_remove, name="wishlist_remove"),
    # Price Alerts
    path("alerts/", views.alerts, name="alerts"),
    path("alerts/create/", views.alert_create, name="alert_create"),
    path("alerts/delete/<int:alert_id>/", views.alert_delete, name="alert_delete"),
]
