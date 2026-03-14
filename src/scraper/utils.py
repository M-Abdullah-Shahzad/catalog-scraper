import logging
import re
from typing import Optional
from urllib.parse import urljoin, urlparse, parse_qs

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 15


def join_url(base: str, url: str) -> str:
    """Resolve relative URLs against a base URL.

    Handles protocol-relative URLs (e.g., //example.com/path) and guards against
    empty inputs.
    """
    if not url:
        return ""
    # Handle protocol-relative URLs (e.g., //example.com/path)
    if url.startswith("//"):
        parsed = urlparse(base)
        return f"{parsed.scheme}:{url}"
    return urljoin(base, url)


def clean_text(value: Optional[str]) -> str:
    """Normalize whitespace and return an empty string for missing text."""
    if value is None:
        return ""
    text = re.sub(r"\s+", " ", value)
    return text.strip()


def parse_price(price_str: Optional[str]) -> Optional[float]:
    """Extract numeric price from a string like "$1,234.56"."""
    if not price_str:
        return None
    text = clean_text(price_str)
    # Keep digits, dots, and commas; remove currency symbols and text
    match = re.search(r"[0-9][0-9,\.]*", text)
    if not match:
        return None
    num = match.group(0).replace(",", "")
    try:
        return float(num)
    except ValueError:
        return None


def extract_page_number(url: str) -> int:
    """Extract the `page` query parameter from a URL. Defaults to 1."""
    try:
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        page_vals = params.get("page")
        if page_vals:
            return int(page_vals[0])
    except Exception:
        pass
    return 1


def safe_get(
    url: str,
    session: Optional[requests.Session] = None,
    timeout: float = DEFAULT_TIMEOUT,
    max_retries: int = 3,
) -> Optional[requests.Response]:
    """Fetch a URL with retries. Returns None if the request cannot be fulfilled."""
    sess = session or requests.Session()
    for attempt in range(1, max_retries + 1):
        try:
            resp = sess.get(url, timeout=timeout)
            resp.raise_for_status()
            return resp
        except Exception as exc:
            logger.debug("Request failed (%s): %s", attempt, exc)
            if attempt == max_retries:
                logger.warning("Giving up fetching %s after %s attempts", url, max_retries)
                return None
    return None


def safe_soup(
    url: str, session: Optional[requests.Session] = None, **kwargs
) -> Optional[BeautifulSoup]:
    """Fetch a URL and parse it with BeautifulSoup. Returns None on failure."""
    resp = safe_get(url, session=session, **kwargs)
    if not resp:
        return None
    return BeautifulSoup(resp.text, "html.parser")
