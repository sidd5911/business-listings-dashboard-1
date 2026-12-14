"""Read data/listings.csv and send it to the FastAPI bulk-insert endpoint in batches.

Run (API must be running):   python scraper/load_to_api.py
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import requests

CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "listings.csv"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--csv", type=Path, default=CSV_PATH)
    ap.add_argument("--batch", type=int, default=200)
    args = ap.parse_args()

    with open(args.csv, newline="", encoding="utf-8") as f:
        rows = [{k: (v or None) for k, v in r.items()} for r in csv.DictReader(f)]
    print(f"Read {len(rows)} rows from {args.csv}")

    inserted = skipped = 0
    for i in range(0, len(rows), args.batch):
        r = requests.post(f"{args.api}/api/listings/bulk", json={"listings": rows[i:i + args.batch]}, timeout=60)
        r.raise_for_status()
        data = r.json()
        inserted += data["inserted"]
        skipped += data["skipped_duplicates"]
        print(f"  batch {i // args.batch + 1}: inserted {data['inserted']}, skipped {data['skipped_duplicates']}")
    print(f"Done. Inserted {inserted}, skipped duplicates {skipped}.")


if __name__ == "__main__":
    main()
