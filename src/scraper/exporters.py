import csv
import logging
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional

logger = logging.getLogger(__name__)


def _normalize_url(url: str) -> str:
    """Normalize URLs for consistent deduplication."""
    return url.lower().rstrip("/")


def _dedupe_key(prod: Dict[str, object]) -> str:
    """Build a stable key for deduplication when URL might be missing."""
    url = prod.get("product_url")
    if url:
        return _normalize_url(str(url))

    # Fall back to title when no URL is available.
    title = str(prod.get("title") or prod.get("title_detail") or "").strip().lower()
    return title


def dedupe_products(products: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Remove duplicate products based on normalized URL or title."""
    seen = {}
    for prod in products:
        key = _dedupe_key(prod)
        if not key:
            continue
        if key in seen:
            continue
        seen[key] = prod
    return list(seen.values())


@dataclass
class CategorySummary:
    category: str
    subcategory: str
    total_products: int
    avg_price: Optional[float]
    min_price: Optional[float]
    max_price: Optional[float]
    missing_description_count: int
    duplicates_removed: int


def build_category_summary(products: List[Dict[str, object]]) -> List[CategorySummary]:
    """Generate summary stats for each category/subcategory grouping."""
    groups = defaultdict(list)
    for prod in products:
        key = (prod.get("category", ""), prod.get("subcategory", ""))
        groups[key].append(prod)

    summary: List[CategorySummary] = []
    for (cat, sub), items in groups.items():
        prices = [p["price"] for p in items if isinstance(p.get("price"), (int, float))]
        missing_desc = sum(1 for p in items if not p.get("description"))

        # Count duplicates based on product URL within this group
        seen = set()
        duplicates = 0
        for p in items:
            url = p.get("product_url")
            if not url:
                continue
            key = _normalize_url(str(url))
            if key in seen:
                duplicates += 1
            else:
                seen.add(key)

        summary.append(
            CategorySummary(
                category=cat,
                subcategory=sub,
                total_products=len(items),
                avg_price=(sum(prices) / len(prices)) if prices else None,
                min_price=min(prices) if prices else None,
                max_price=max(prices) if prices else None,
                missing_description_count=missing_desc,
                duplicates_removed=duplicates,
            )
        )

    return summary


def export_products_csv(products: List[Dict[str, object]], output_file: Path) -> None:
    """Export the product dataset to a CSV file."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "category",
        "subcategory",
        "title",
        "price",
        "product_url",
        "image_url",
        "description",
        "review_text",
        "specs",
        "source_page_url",
        "source_page_number",
    ]

    with output_file.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for prod in products:
            row = {k: prod.get(k, "") for k in fieldnames}
            # Serialize specs list
            specs = prod.get("specs")
            if isinstance(specs, list):
                row["specs"] = "; ".join(str(x) for x in specs)
            writer.writerow(row)

    logger.info("Wrote products CSV to %s", output_file)


def export_category_summary_csv(summaries: List[CategorySummary], output_file: Path) -> None:
    """Export category summary stats to CSV."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "category",
        "subcategory",
        "total_products",
        "avg_price",
        "min_price",
        "max_price",
        "missing_description_count",
        "duplicates_removed",
    ]
    with output_file.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for s in summaries:
            writer.writerow(
                {
                    "category": s.category,
                    "subcategory": s.subcategory,
                    "total_products": s.total_products,
                    "avg_price": s.avg_price,
                    "min_price": s.min_price,
                    "max_price": s.max_price,
                    "missing_description_count": s.missing_description_count,
                    "duplicates_removed": s.duplicates_removed,
                }
            )

    logger.info("Wrote category summary CSV to %s", output_file)
