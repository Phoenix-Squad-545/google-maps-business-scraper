# ScrapeAtlas Google Maps Business Scraper

## Contents
- `scrapeatlas_scraper.py` — Python scraper script
- `requirements.txt` — required Python packages

## Setup

1. Install Python 3.9 or later.
2. Open a terminal in this folder.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Set your ScrapeAtlas API key as an environment variable, or enter it when prompted.

   **Windows PowerShell**
   ```powershell
   $env:SCRAPEATLAS_API_KEY="YOUR_API_KEY"
   python scrapeatlas_scraper.py
   ```

   **macOS / Linux**
   ```bash
   export SCRAPEATLAS_API_KEY="YOUR_API_KEY"
   python scrapeatlas_scraper.py
   ```

5. Run the script:

   ```bash
   python scrapeatlas_scraper.py
   ```

The script is configured to search for hospitals in Bangalore and request up to 10 business records. It exports results to `google_maps_businesses13.xlsx` when records are collected.

## Configuration

Edit `SEARCH_QUERY`, `LOCATION`, `MAX_RESULTS`, and `OUTPUT_FILE` near the top of `scrapeatlas_scraper.py` to change the search.

Keep your API key private. Do not hard-code it into the script or share it in the ZIP file.
