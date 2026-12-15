# Internshala Product Teardown

A data-backed product teardown analyzing **5,000 Google Play Store reviews** across **Internshala (2,600)**, **Apna (1,200)**, and **Naukri (1,200)** to diagnose user trust leaks, size the top problems, and prototype **Trust Shield**.

## Repository Structure
- [`INTERNSHALA_PRODUCT_TEARDOWN.md`](INTERNSHALA_PRODUCT_TEARDOWN.md) — Full 6-phase product teardown report (Summary, Method, Findings, Persona, RICE, Metrics, Limitations).
- [`prototype/index.html`](prototype/index.html) — Interactive 6-screen clickable mobile prototype (*Trust Shield*).
- [`scripts/01_scrape_reviews.py`](scripts/01_scrape_reviews.py) — Reproducible Play Store scraper.
- [`scripts/02_code_and_tag.py`](scripts/02_code_and_tag.py) — 7-theme codebook tagger + 500-review audit sample generator.
- [`scripts/03_analyze_and_chart.py`](scripts/03_analyze_and_chart.py) — Problem sizing & chart generator (`charts/`).
- `data/raw/` & `data/processed/` — Raw scraped CSVs, tagged datasets, and summary metrics.
