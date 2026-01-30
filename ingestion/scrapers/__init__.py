from .asaxiy import AsaxiyScraper

SCRAPER_REGISTRY = {
    "asaxiy": AsaxiyScraper,
}


def get_scraper(slug):
    cls = SCRAPER_REGISTRY.get(slug)
    if cls is None:
        raise ValueError(f"No scraper registered for store slug: {slug}")
    return cls()
