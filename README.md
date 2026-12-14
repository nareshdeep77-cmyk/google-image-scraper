# Automated Google Image Scraper & Metadata Pipeline

An automated Python data-collection pipeline built with **Selenium, Requests, Pillow, and Pandas** to scrape topic-specific images from search engines, filter low-resolution assets, and generate a structured metadata dataset (`CSV`) for Computer Vision and Data Analytics workflows.

## Key Features
- **Automated Browser Control:** Uses Selenium WebDriver with custom user-agent headers and `navigator.webdriver` masking to handle dynamic page scrolling and consent popups.
- **Multi-Engine Fallback:** Automatically switches to Bing Images if Google rate-limits or blocks automated requests, ensuring uninterrupted data collection.
- **Image Validation & Filtering:** Uses **Pillow (PIL)** to verify image integrity, filter out low-resolution icons (`< 100x100 px`), and standardize outputs to `.jpg` format.
- **Structured Metadata Logging:** Exports a clean `image_metadata.csv` file containing Image ID, Keyword, Source Engine, Resolution (`width` x `height`), Aspect Ratio, and Source URL.

## Tech Stack
- **Language:** Python 3
- **Automation & Scraping:** Selenium WebDriver, Requests
- **Data Processing & Image Handling:** Pandas, Pillow (PIL)

## Sample Output
See the [`images_solar_panels/`](./images_solar_panels) directory for a sample batch of scraped images alongside the generated [`image_metadata.csv`](./images_solar_panels/image_metadata.csv).

## How to Run Locally
```bash
pip install -r requirements.txt
python scraper.py