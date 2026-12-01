# E-commerce Catalog Scraper

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python) ![Scraping](https://img.shields.io/badge/Scraping-BeautifulSoup-success) ![Tests](https://img.shields.io/badge/Tests-pytest-blue)

A Python scraper for the static e-commerce training site at [webscraper.io](https://webscraper.io/test-sites/e-commerce/static). It discovers categories and subcategories, follows pagination, visits product detail pages and exports normalized CSV files.

## Features
- Dynamic category and subcategory discovery.
- Paginated listing traversal.
- Product detail-page extraction.
- Extracts title, price, URL, image, description, review count and available specifications.
- Exports `data/products.csv` and `data/category_summary.csv`.
- Deduplication based primarily on product URL.

## Scraping workflow

```mermaid
flowchart TD
 A[Start crawler] --> B[Discover categories]
 B --> C[Visit subcategories]
 C --> D[Follow listing pagination]
 D --> E[Collect product URLs]
 E --> F[Fetch product detail pages]
 F --> G[Parse and normalize fields]
 G --> H[Deduplicate records]
 H --> I[Export product CSV]
 H --> J[Export category summary]
```

## Stack
Python, uv, requests, BeautifulSoup and pytest.

## Prerequisites
- Python version specified in `.python-version`.
- [uv](https://docs.astral.sh/uv/) package manager.

## Installation

```bash
git clone https://github.com/M-Abdullah-Shahzad/catalog-scraper.git
cd catalog-scraper
uv sync
```

## Run

```bash
uv run python main.py
```

Generated files:
- `data/products.csv`
- `data/category_summary.csv`

## Tests

```bash
uv run pytest
```

The repository includes pytest-based test support. The documented test command should be run locally; this README update does not claim a test pass.

| Test area | Expected behaviour |
|---|---|
| URL joining | Relative and protocol-relative links resolve correctly |
| Parsing | Available product fields are extracted |
| Pagination | Listing pages are traversed |
| Deduplication | Repeated product URLs are not exported twice |
| Export | CSV headers and rows are written to expected paths |

## Project structure

```text
pyproject.toml
main.py
src/
  scraper/
    crawler.py
    parsers.py
    exporters.py
    utils.py
tests/
  conftest.py
  test_utils.py
data/
```

## Responsible scraping and limitations
The target is a static training site. Its HTML structure may change, and JavaScript-rendered content is not supported by the described implementation. Use polite request rates, respect site terms and robots guidance, and avoid overloading the target.

## License
See repository for licensing terms.
