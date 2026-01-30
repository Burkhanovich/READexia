import abc
import logging
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ScrapedBook:
    """Normalized data structure returned by every scraper."""

    title: str
    authors: str
    isbn13: str = ""
    isbn10: str = ""
    description: str = ""
    cover_image_url: str = ""
    language: str = ""
    published_year: Optional[int] = None
    price_uzs: Decimal = Decimal("0")
    original_price: Optional[Decimal] = None
    format: str = "paperback"
    availability: str = "in_stock"
    product_url: str = ""


class BaseScraper(abc.ABC):
    """
    Abstract base for all bookstore scrapers.

    Subclasses must implement:
        - store_slug: property returning the Bookstore.slug
        - scrape() -> list[ScrapedBook]
    """

    @property
    @abc.abstractmethod
    def store_slug(self) -> str:
        ...

    @abc.abstractmethod
    def scrape(self) -> list[ScrapedBook]:
        """Fetch and parse listings from the bookstore. Return list of ScrapedBook."""
        ...

    def log(self, msg: str):
        logger.info(f"[{self.store_slug}] {msg}")
