import argparse
import logging
from pathlib import Path

from scraper.crawler import CatalogCrawler
from scraper.exporters import (
    build_category_summary,
    dedupe_products,
    export_category_summary_csv,
    export_products_csv,
)


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def parse_args():
    parser = argparse.ArgumentParser(description="Catalog scraper for webscraper.io test site")
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=Path("data"),
        help="Output directory for generated CSV files",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default="https://webscraper.io/test-sites/e-commerce/static",
        help="Base URL for the catalog (default: webscraper.io test site)",
    )
    return parser.parse_args()


def main():
    configure_logging()
    args = parse_args()

    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)

    crawler = CatalogCrawler(base_url=args.base_url)
    products = crawler.crawl()

    logging.info("Total products collected before deduplication: %s", len(products))

    # Deduplicate products
    unique_products = dedupe_products(products)

    products_csv_path = output_dir / "products.csv"
    summary_csv_path = output_dir / "category_summary.csv"

    export_products_csv(unique_products, products_csv_path)

    summary = build_category_summary(unique_products)
    export_category_summary_csv(summary, summary_csv_path)

    logging.info("Scraping complete. Products: %s, summary entries: %s", len(unique_products), len(summary))


if __name__ == "__main__":
    main()
