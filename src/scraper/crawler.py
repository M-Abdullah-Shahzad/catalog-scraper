from __future__ import annotations

import logging
from typing import Dict, Iterable, List, Optional

import requests

from .parsers import (
    parse_categories,
    parse_pagination_links,
    parse_product_card,
    parse_product_detail,
    parse_subcategories,
)
from .utils import clean_text, extract_page_number, safe_soup

logger = logging.getLogger(__name__)

DEFAULT_USER_AGENT = "catalog-scraper/1.0 (+https://github.com)"


class CatalogCrawler:
    """Crawler for the Web Scraper test e-commerce catalog."""

    def __init__(
        self,
        base_url: str = "https://webscraper.io/test-sites/e-commerce/static",
        session: Optional[requests.Session] = None,
    ):
        self.base_url = base_url
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": DEFAULT_USER_AGENT})

    def crawl(self) -> List[Dict[str, object]]:
        """Crawl the entire catalog and return a list of product records."""
        products: List[Dict[str, object]] = []
        root_soup = safe_soup(self.base_url, session=self.session)
        if not root_soup:
            logger.error("Failed to fetch base URL: %s", self.base_url)
            return products

        categories = parse_categories(root_soup, self.base_url)
        logger.info("Discovered %s categories", len(categories))

        for cat in categories:
            cat_name = clean_text(cat.get("name", ""))
            cat_url = cat.get("url")
            if not cat_url:
                continue

            subcategories = self._discover_subcategories(cat_name, cat_url)
            if not subcategories:
                # Treat the category page itself as a single subcategory
                subcategories = [{"name": cat_name, "url": cat_url}]

            for sub in subcategories:
                sub_name = clean_text(sub.get("name", ""))
                sub_url = sub.get("url")
                if not sub_url:
                    continue

                page_urls = self._discover_listing_pages(sub_url)
                if not page_urls:
                    page_urls = [sub_url]

                logger.info(
                    "Crawling subcategory %s/%s with %s page(s)",
                    cat_name,
                    sub_name,
                    len(page_urls),
                )

                for page_url in page_urls:
                    page_soup = safe_soup(page_url, session=self.session)
                    if not page_soup:
                        continue

                    page_number = extract_page_number(page_url)
                    page_products = []
                    for card in page_soup.select("div.thumbnail"):
                        prod = parse_product_card(
                            card,
                            base_url=self.base_url,
                            category=cat_name,
                            subcategory=sub_name,
                            page_url=page_url,
                        )
                        if not prod:
                            continue
                        prod["source_page_number"] = page_number
                        page_products.append(prod)
                    
                    logger.info("Found %s products on page %s", len(page_products), page_url)
                    products.extend(page_products)

        logger.info("Collected %s products from all pages", len(products))

        # Enrich with product detail pages
        for prod in products:
            detail_url = prod.get("product_url")
            if not detail_url:
                continue
            soup = safe_soup(detail_url, session=self.session)
            if not soup:
                continue
            details = parse_product_detail(soup, self.base_url, detail_url)
            prod.update(details)

        return products

    def _discover_subcategories(self, category_name: str, category_url: str) -> List[Dict[str, str]]:
        """Discover subcategory links for a category."""
        soup = safe_soup(category_url, session=self.session)
        if not soup:
            return []
        subcategories = parse_subcategories(soup, self.base_url, category_url)
        return subcategories

    def _discover_listing_pages(self, subcategory_url: str) -> List[str]:
        """Discover paginated listing pages for a subcategory."""
        soup = safe_soup(subcategory_url, session=self.session)
        if not soup:
            return []

        pages = parse_pagination_links(soup, subcategory_url)
        # Always include the first page
        result = [subcategory_url.rstrip("/")]
        for p in pages:
            if p not in result:
                result.append(p)
        return result
