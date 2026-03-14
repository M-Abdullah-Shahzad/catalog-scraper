# Catalog Scraper Mini Project

This project implements a **catalog scraper** for the test e-commerce site at:

- https://webscraper.io/test-sites/e-commerce/static

It demonstrates: **GitHub branching workflow**, **uv-based Python project management**, **BeautifulSoup scraping**, **pagination traversal**, **detail page scraping**, and **clean CSV exports**.

---

## ✅ What it does

- Discovers **categories** and **subcategories** dynamically (no hardcoding)
- Follows **paginated listing pages** for each subcategory
- Collects **product links** and visits each **product detail page**
- Extracts & cleans:
  - category / subcategory
  - product title
  - price (normalized to float)
  - product URL
  - image URL
  - description
  - review count (if available)
  - important spec/detail field (when available)
  - source page number
- Produces two output files:
  - `data/products.csv`
  - `data/category_summary.csv`

---

## 🧰 Tech stack (required)

- Python
- **uv** (project & dependency management)
- requests
- beautifulsoup4
- pytest (for tests)

---

## 🚀 Setup (uv)

```bash
# Ensure you are in the project root
cd "c:\Users\usama\AppData\Roaming\jupyter\runtime\T&T Quiz 0083"

# Install (sync) dependencies
uv sync
```

> The project is configured via `pyproject.toml`, and dependencies are managed with `uv`.

---

## ▶️ Run the scraper

```bash
uv run python main.py
```

Outputs are written to:
- `data/products.csv`
- `data/category_summary.csv`

---

## 🧪 Run tests

```bash
uv run pytest
```

---

## 🌲 Branch workflow followed (as required)

1. `master` (main) - baseline scaffold
2. `dev` - development integration branch
3. `feature/catalog-navigation` - improved category + subcategory discovery
4. `feature/product-details` - enhanced detail-page parsing (reviews, specs)
5. `fix/url-resolution` - improved URL joining (protocol-relative / edge cases)
6. `fix/deduplication` - improved dedupe logic in exports
7. Merged features/fixes into `dev` and then `dev` into `master`

---

## 📝 Assumptions

- The site structure is stable and uses consistent URL patterns.
- Pagination is driven via `?page=` query parameters.
- Product uniqueness is determined primarily by product URL.

---

## ⚠️ Limitations

- If the site changes its HTML structure (class names, layout), the scraper may need selector updates.
- The scraper does not support JavaScript-driven content (the target site is static).
- Rate limiting / politeness is minimal (no delays). Use responsibly.

---

## 📁 Project structure

```
project/
├── pyproject.toml
├── README.md
├── data/
│   ├── products.csv
│   └── category_summary.csv
├── src/
│   ├── main.py
│   └── scraper/
│       ├── crawler.py
│       ├── parsers.py
│       ├── exporters.py
│       └── utils.py
└── tests/
    ├── conftest.py
    └── test_utils.py
```
