"""Collect real business listings from OpenStreetMap using the free Overpass API.

Why OpenStreetMap?  Google Maps / Justdial / Sulekha forbid automated scraping in their
terms of service. OpenStreetMap data is open (ODbL licence) and the Overpass API is made
for programmatic use, so this is a legal, stable way to get 500+ listings.

Run (from the backend folder):
    python scraper/osm_scraper.py                 # default cities, writes ../data/listings.csv
    python scraper/osm_scraper.py --cities Delhi Pune --per-city 120

Data (c) OpenStreetMap contributors, licensed under ODbL.
"""
from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import requests

ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
HEADERS = {"User-Agent": "business-listings-dashboard/1.0 (student assignment)"}
DEFAULT_CITIES = ["Delhi", "Mumbai", "Bengaluru", "Hyderabad", "Chennai",
                  "Kolkata", "Pune", "Jaipur", "Lucknow", "Ahmedabad"]
OUT = Path(__file__).resolve().parents[2] / "data" / "listings.csv"
FIELDS = ["business_name", "category", "city", "address", "phone", "source"]


def build_query(city: str, limit: int) -> str:
    return f"""
    [out:json][timeout:90];
    area["name"="{city}"]["boundary"="administrative"]->.a;
    (
      node(area.a)["name"]["amenity"~"^(restaurant|cafe|bank|pharmacy|clinic|dentist|school|fuel|fast_food|hospital)$"];
      node(area.a)["name"]["shop"];
    );
    out tags {limit};
    """


def tag_to_category(tags: dict) -> str:
    for key in ("amenity", "shop"):
        if tags.get(key):
            return tags[key].replace("_", " ").title()
    return "Other"


def tags_to_address(tags: dict) -> str:
    parts = [tags.get("addr:housenumber"), tags.get("addr:street"),
             tags.get("addr:suburb") or tags.get("addr:neighbourhood"), tags.get("addr:postcode")]
    full = tags.get("addr:full")
    return full or ", ".join(p for p in parts if p)


def parse_elements(elements: list, city: str) -> list[dict]:
    rows = []
    for el in elements:
        t = el.get("tags", {})
        if not t.get("name"):
            continue
        rows.append({
            "business_name": t["name"].strip(),
            "category": tag_to_category(t),
            "city": city,
            "address": tags_to_address(t),
            "phone": (t.get("phone") or t.get("contact:phone") or "").strip(),
            "source": "OpenStreetMap",
        })
    return rows


def fetch_city(city: str, limit: int) -> list[dict]:
    query = build_query(city, limit)
    for attempt in range(3):
        for url in ENDPOINTS:
            try:
                r = requests.post(url, data={"data": query}, headers=HEADERS, timeout=120)
                if r.status_code == 200:
                    return parse_elements(r.json().get("elements", []), city)
                print(f"  {url} -> HTTP {r.status_code}, retrying")
            except requests.RequestException as exc:
                print(f"  {url} -> {exc}")
        time.sleep(5 * (attempt + 1))
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="+", default=DEFAULT_CITIES)
    ap.add_argument("--per-city", type=int, default=100)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()

    seen, rows = set(), []
    for city in args.cities:
        print(f"Fetching {city} ...")
        for row in fetch_city(city, args.per_city):
            key = (row["business_name"].lower(), city, row["address"].lower())
            if key not in seen:
                seen.add(key)
                rows.append(row)
        time.sleep(3)  # be polite to the free public API

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} unique listings to {args.out}")
    if len(rows) < 500:
        print("Less than 500 rows: raise --per-city or add more --cities.")


if __name__ == "__main__":
    main()
