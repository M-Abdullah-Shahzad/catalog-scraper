from __future__ import annotations

import re
from typing import Dict, List, Optional

from bs4 import BeautifulSoup

from .utils import clean_text, join_url, parse_price


def parse_categories(soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
    """Parse top-level categories from the main catalog page."""

    categories: List[Dict[str, str]] = []
    for a in soup.select("div.sidebar-nav a.category-link"):
        name = clean_text(a.get_text())
        href = a.get("href")
        if not href or not name:
            continue
        categories.append({"name": name, "url": join_url(base_url, href)})
    return categories


from urllib.parse import urlparse


def parse_subcategories(
    soup: BeautifulSoup, base_url: str, category_url: str
) -> List[Dict[str, str]]:
    """Find subcategory links under a category page.

    Returns a list of dicts with keys: name, url.
    """
    subcategories: List[Dict[str, str]] = []
    seen_urls = set()

    # Normalize the base category path for comparison
    category_parsed = urlparse(category_url)
    category_path = category_parsed.path.rstrip("/")

    for a in soup.select("a[href]"):
        href = a.get("href")
        if not href:
            continue
        # Ignore product links.
        if "/product/" in href:
            continue
        full_url = join_url(base_url, href)

        parsed = urlparse(full_url)
        if not parsed.path.startswith(category_path + "/"):
            continue

        # Only consider first-level subpaths under the category.
        remainder = parsed.path[len(category_path) :].strip("/")
        if not remainder or "/" in remainder:
            continue

        # Skip the category page itself
        if full_url.rstrip("/") == category_url.rstrip("/"):
            continue
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        text = clean_text(a.get_text())
        if not text:
            # Fallback to last segment of the URL if the link has no text
            text = full_url.rstrip("/").split("/")[-1]
        subcategories.append({"name": text, "url": full_url})

    return subcategories


def parse_pagination_links(soup: BeautifulSoup, base_url: str) -> List[str]:
    """Return a list of unique paginated listing page URLs found on a listing page."""
    import re
    page_numbers = set()
    
    # Find all pagination links
    for a in soup.select("a[href]"):
        href = a.get("href")
        if not href:
            continue
        # Look for ?page=N pattern
        match = re.search(r'\?page=(\d+)', href)
        if match:
            page_numbers.add(int(match.group(1)))
    
    if not page_numbers:
        return []
    
    max_page = max(page_numbers)
    base_url_clean = base_url.rstrip('/')
    
    # Generate all page URLs from 1 to max_page
    links = []
    for page in range(1, max_page + 1):
        links.append(f"{base_url_clean}?page={page}")
    
    return links


def parse_product_card(
    card: BeautifulSoup, base_url: str, category: str, subcategory: str, page_url: str
) -> Optional[Dict[str, object]]:
    """Extract basic product info from a listing card."""
    # Try multiple selectors for the title link
    title_tag = (
        card.select_one("a.title") or
        card.select_one("a[href*='/product/']") or
        card.select_one("h4 a") or
        card.select_one("a")
    )
    if not title_tag:
        return None

    detail_href = title_tag.get("href")
    if not detail_href:
        return None

    prod_url = join_url(base_url, detail_href)
    title = clean_text(title_tag.get_text() or title_tag.get("title") or "")

    price_text = ""
    price_tag = card.select_one("h4.price")
    if price_tag:
        price_text = clean_text(price_tag.get_text())

    image_tag = card.select_one("img")
    image_url = ""
    if image_tag and image_tag.get("src"):
        image_url = join_url(base_url, image_tag.get("src"))

    description_tag = card.select_one("p.description")
    description = clean_text(description_tag.get_text()) if description_tag else ""

    return {
        "category": category,
        "subcategory": subcategory,
        "title": title,
        "price": parse_price(price_text),
        "price_raw": price_text,
        "product_url": prod_url,
        "image_url": image_url,
        "listing_description": description,
        "source_page_url": page_url,
        "source_page_number": None,
    }


def parse_product_detail(soup: BeautifulSoup, base_url: str, product_url: str) -> Dict[str, object]:
    """Extract details from a product detail page."""
    data: Dict[str, object] = {}

    title_tag = soup.select_one("h4.title")
    if title_tag:
        data["title_detail"] = clean_text(title_tag.get_text())

    price_tag = soup.select_one("h4.price")
    if price_tag:
        data["price_detail"] = parse_price(clean_text(price_tag.get_text()))

    desc_tag = soup.select_one("p.description")
    data["description"] = clean_text(desc_tag.get_text()) if desc_tag else ""

    image_tag = soup.select_one("img.img-responsive")
    if image_tag and image_tag.get("src"):
        data["image_url_detail"] = join_url(base_url, image_tag.get("src"))

    # Review / rating info
    rating_text = ""
    rating_count = None
    rating_block = soup.select_one("div.ratings")
    if rating_block:
        rating_text = clean_text(rating_block.get_text(separator=" "))
        match = re.search(r"(\d+)\s*reviews?", rating_text, re.IGNORECASE)
        if match:
            rating_count = int(match.group(1))
    data["review_text"] = rating_text
    data["review_count"] = rating_count

    # Extract any list-style specs if available
    specs = []
    for li in soup.select("div.caption ul li"):
        text = clean_text(li.get_text())
        if text:
            specs.append(text)
    if specs:
        data["specs"] = specs
        # Provide a single "important_detail" field for easy reporting
        data["important_detail"] = specs[0]

    return data
