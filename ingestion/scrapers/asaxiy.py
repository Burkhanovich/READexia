"""
Asaxiy.uz book scraper adapter.

Asaxiy (https://asaxiy.uz) is one of the largest online retailers in Uzbekistan.
Their book catalog is at https://asaxiy.uz/product/knigi-kantstovary-i-souveniры

This adapter provides:
  - A working HTML parser for Asaxiy's book listing pages
  - Stubbed fetch method (returns example data by default) to avoid
    hammering the live site during development / CI

To enable live scraping, set ASAXIY_LIVE_SCRAPE=True in Django settings.
"""

import logging
from decimal import Decimal

import requests
from bs4 import BeautifulSoup
from django.conf import settings

from .base import BaseScraper, ScrapedBook

logger = logging.getLogger(__name__)

ASAXIY_BASE = "https://asaxiy.uz"
BOOKS_URL = f"{ASAXIY_BASE}/product/knigi-kantstovary-i-souveniry"


class AsaxiyScraper(BaseScraper):
    store_slug = "asaxiy"

    def scrape(self) -> list[ScrapedBook]:
        if getattr(settings, "ASAXIY_LIVE_SCRAPE", False):
            return self._scrape_live()
        return self._scrape_stub()

    # ------------------------------------------------------------------
    # Live scraper (opt-in)
    # ------------------------------------------------------------------
    def _scrape_live(self) -> list[ScrapedBook]:
        self.log("Starting live scrape from asaxiy.uz ...")
        results: list[ScrapedBook] = []
        page = 1

        while page <= 5:  # cap at 5 pages to be polite
            url = f"{BOOKS_URL}?page={page}"
            self.log(f"Fetching {url}")
            try:
                resp = requests.get(url, timeout=15, headers={
                    "User-Agent": "READexia-Bot/1.0 (book price comparison)"
                })
                resp.raise_for_status()
            except requests.RequestException as exc:
                self.log(f"HTTP error on page {page}: {exc}")
                break

            books_on_page = self._parse_listing_page(resp.text)
            if not books_on_page:
                break
            results.extend(books_on_page)
            page += 1

        self.log(f"Live scrape finished: {len(results)} items found.")
        return results

    def _parse_listing_page(self, html: str) -> list[ScrapedBook]:
        """Parse a single Asaxiy product listing page."""
        soup = BeautifulSoup(html, "lxml")
        items: list[ScrapedBook] = []

        for card in soup.select(".product__item"):
            try:
                title_el = card.select_one(".product__item__info a")
                if not title_el:
                    continue

                title = title_el.get_text(strip=True)
                product_url = ASAXIY_BASE + title_el.get("href", "")

                img_el = card.select_one(".product__item__img img")
                cover_url = img_el.get("src", "") if img_el else ""

                price_el = card.select_one(".product__item__price .price")
                price_text = price_el.get_text(strip=True) if price_el else "0"
                price = self._parse_price(price_text)

                old_price_el = card.select_one(".product__item__price .old-price")
                original_price = None
                if old_price_el:
                    original_price = self._parse_price(old_price_el.get_text(strip=True))

                items.append(
                    ScrapedBook(
                        title=title,
                        authors="",  # Asaxiy doesn't always show author on listing
                        cover_image_url=cover_url,
                        price_uzs=price,
                        original_price=original_price,
                        product_url=product_url,
                        language="uz",
                    )
                )
            except Exception:
                logger.exception("Error parsing Asaxiy product card")
                continue

        return items

    @staticmethod
    def _parse_price(text: str) -> Decimal:
        """Convert '150 000 сум' -> Decimal(150000)."""
        digits = "".join(ch for ch in text if ch.isdigit())
        return Decimal(digits) if digits else Decimal("0")

    # ------------------------------------------------------------------
    # Stub scraper (default for development)
    # ------------------------------------------------------------------
    def _scrape_stub(self) -> list[ScrapedBook]:
        self.log("Using STUB data (set ASAXIY_LIVE_SCRAPE=True for live scraping)")
        return [
            ScrapedBook(
                title="Atomic Habits",
                authors="James Clear",
                isbn13="9780735211292",
                description="An Easy & Proven Way to Build Good Habits & Break Bad Ones.",
                cover_image_url="https://m.media-amazon.com/images/I/81YkqyaFVEL._SL1500_.jpg",
                language="en",
                published_year=2018,
                price_uzs=Decimal("89000"),
                original_price=Decimal("120000"),
                format="paperback",
                availability="in_stock",
                product_url="https://asaxiy.uz/product/knigi/atomic-habits",
            ),
            ScrapedBook(
                title="Rich Dad Poor Dad",
                authors="Robert Kiyosaki",
                isbn13="9781612681139",
                description="What the Rich Teach Their Kids About Money.",
                cover_image_url="https://m.media-amazon.com/images/I/81bsw6fnUiL._SL1500_.jpg",
                language="en",
                published_year=2017,
                price_uzs=Decimal("75000"),
                original_price=None,
                format="paperback",
                availability="in_stock",
                product_url="https://asaxiy.uz/product/knigi/rich-dad-poor-dad",
            ),
            ScrapedBook(
                title="Python Crash Course",
                authors="Eric Matthes",
                isbn13="9781593279288",
                description="A Hands-On, Project-Based Introduction to Programming.",
                cover_image_url="https://m.media-amazon.com/images/I/81pyqETbGsL._SL1500_.jpg",
                language="en",
                published_year=2019,
                price_uzs=Decimal("110000"),
                original_price=Decimal("145000"),
                format="paperback",
                availability="in_stock",
                product_url="https://asaxiy.uz/product/knigi/python-crash-course",
            ),
            ScrapedBook(
                title="Маленький принц",
                authors="Антуан де Сент-Экзюпери",
                isbn13="9785389077",
                description="Классическая повесть-сказка.",
                cover_image_url="",
                language="ru",
                published_year=1943,
                price_uzs=Decimal("45000"),
                original_price=None,
                format="hardcover",
                availability="in_stock",
                product_url="https://asaxiy.uz/product/knigi/malenkiy-prints",
            ),
            ScrapedBook(
                title="Clean Code",
                authors="Robert C. Martin",
                isbn13="9780132350884",
                description="A Handbook of Agile Software Craftsmanship.",
                cover_image_url="https://m.media-amazon.com/images/I/41xShlnTZTL._SL1500_.jpg",
                language="en",
                published_year=2008,
                price_uzs=Decimal("130000"),
                original_price=Decimal("160000"),
                format="paperback",
                availability="in_stock",
                product_url="https://asaxiy.uz/product/knigi/clean-code",
            ),
        ]
