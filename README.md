# Swiss Companies Job Scraper

A web scraper to extract job listings from Swiss companies using Playwright.

## Companies
- Bär Dachtechnik AG
- NEBA Gruppe
- NEBA Platten AG
- NEBA Maler AG
- NEBA Therm AG
- NEBA Renocasa AG
- Siegrist und Tschuor AG
- NEGRI Immobilien AG

## Tech Stack
- Python
- Playwright
- CSV

## Setup
```bash
pip install playwright
playwright install chromium
```

## Run
```bash
python scraper.py
```

## Output
CSV file: `job_data.csv`

## CSV Columns
- Company
- Job Title
- Heading1, Heading1 Data
- Heading2, Heading2 Data
- Heading3, Heading3 Data
- PDF Name, PDF URL
- Second Heading, Second Heading Data
- Nested Name, Nested Desc
- Phone1, Phone2, Email
