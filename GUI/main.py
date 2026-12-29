import csv
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from scraper import scrape_countries

BASE = Path(__file__).parent
CSV_FILE = BASE / "countries_raw.csv"

app = FastAPI(title="Country Scraper")


@app.get("/")
def home():
    return FileResponse(BASE / "index.html")


@app.post("/scrape")
def scrape():
    try:
        rows = scrape_countries()
        with CSV_FILE.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["country", "capital", "population"])
            writer.writeheader()
            writer.writerows(rows)
    except Exception as e:
        print(repr(e))
        raise HTTPException(500, "Scraping failed. Check the server terminal.")
    return rows


@app.get("/download")
def download():
    if not CSV_FILE.exists():
        raise HTTPException(404, "Run the scraper first.")
    return FileResponse(CSV_FILE, filename="countries.csv", media_type="text/csv")