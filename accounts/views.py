from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Min, Q
from django.shortcuts import get_object_or_404, redirect, render

from catalog.models import Book
from .models import PriceAlert, Wishlist


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully.")
            return redirect("catalog:home")
    else:
        form = UserCreationForm()
    return render(request, "accounts/register.html", {"form": form})


# --- Wishlist ---


@login_required
def wishlist(request):
    items = (
        Wishlist.objects.filter(user=request.user)
        .select_related("book")
        .order_by("-created_at")
    )
    # Annotate with cheapest price
    book_ids = [item.book_id for item in items]
    price_map = {}
    if book_ids:
        from catalog.models import BookListing

        qs = (
            BookListing.objects.filter(
                book_id__in=book_ids, availability="in_stock"
            )
            .values("book_id")
            .annotate(min_price=Min("price_uzs"))
        )
        price_map = {row["book_id"]: row["min_price"] for row in qs}

    for item in items:
        item.current_min_price = price_map.get(item.book_id)

    return render(request, "accounts/wishlist.html", {"items": items})


@login_required
def wishlist_add(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    Wishlist.objects.get_or_create(user=request.user, book=book)
    messages.success(request, f'"{book.title}" added to wishlist.')
    return redirect("catalog:book_detail", slug=book.slug)


@login_required
def wishlist_remove(request, book_id):
    Wishlist.objects.filter(user=request.user, book_id=book_id).delete()
    messages.info(request, "Removed from wishlist.")
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER", "/")
    return redirect(next_url)


# --- Price Alerts ---


@login_required
def alerts(request):
    user_alerts = (
        PriceAlert.objects.filter(user=request.user)
        .select_related("book")
        .order_by("-created_at")
    )
    return render(request, "accounts/alerts.html", {"alerts": user_alerts})


@login_required
def alert_create(request):
    if request.method == "POST":
        book_id = request.POST.get("book_id")
        target_price = request.POST.get("target_price")
        book = get_object_or_404(Book, pk=book_id)
        PriceAlert.objects.create(
            user=request.user,
            book=book,
            target_price=int(target_price),
        )
        messages.success(request, f"Price alert set for {book.title}.")
        return redirect("catalog:book_detail", slug=book.slug)
    return redirect("catalog:home")


@login_required
def alert_delete(request, alert_id):
    PriceAlert.objects.filter(pk=alert_id, user=request.user).delete()
    messages.info(request, "Alert deleted.")
    return redirect("accounts:alerts")
