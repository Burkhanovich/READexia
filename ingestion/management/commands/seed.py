"""
Seed the database with initial bookstores and run the stub scraper
so there is data to browse immediately after setup.

Usage:  python manage.py seed
"""

from django.core.management.base import BaseCommand

from catalog.models import Bookstore
from ingestion.tasks import catalog_sync


class Command(BaseCommand):
    help = "Seed bookstores and run stub scrapers to populate initial data."

    def handle(self, *args, **options):
        stores = [
            {
                "name": "Asaxiy",
                "slug": "asaxiy",
                "base_url": "https://asaxiy.uz",
                "logo_url": "https://asaxiy.uz/favicon.ico",
            },
        ]

        for data in stores:
            obj, created = Bookstore.objects.get_or_create(
                slug=data["slug"],
                defaults=data,
            )
            status = "CREATED" if created else "exists"
            self.stdout.write(f"  Bookstore '{obj.name}' — {status}")

        self.stdout.write("\nRunning catalog sync (stub data) ...")
        # Run synchronously (not via Celery) for seeding
        result = catalog_sync.apply()
        if result.successful():
            self.stdout.write(self.style.SUCCESS("\nSeed complete! Browse http://localhost:8000"))
        else:
            self.stdout.write(self.style.ERROR(f"\nSync failed: {result.result}"))
