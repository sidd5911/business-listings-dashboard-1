"""Make 600 MOCK business listings (used when real scraping is blocked / offline).

All names, addresses and phone numbers are invented. Phone numbers start with +91 0...
which is not a valid Indian number, so they can never belong to a real person.
Sources are labelled "Mock ..." so nobody mistakes this for real scraped data.

Run (from the backend folder):  python scraper/generate_sample_data.py
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "data" / "listings.csv"
random.seed(42)

CITIES = {  # city -> (weight, localities)
    "Delhi": (14, ["Connaught Place", "Karol Bagh", "Lajpat Nagar", "Saket", "Rohini", "Dwarka"]),
    "Mumbai": (14, ["Andheri West", "Bandra", "Dadar", "Powai", "Borivali", "Colaba"]),
    "Bengaluru": (13, ["Indiranagar", "Koramangala", "Whitefield", "Jayanagar", "HSR Layout", "Malleshwaram"]),
    "Hyderabad": (10, ["Banjara Hills", "Madhapur", "Gachibowli", "Secunderabad", "Kukatpally"]),
    "Chennai": (9, ["T Nagar", "Adyar", "Anna Nagar", "Velachery", "Mylapore"]),
    "Kolkata": (8, ["Salt Lake", "Park Street", "Howrah", "Gariahat", "New Town"]),
    "Pune": (9, ["Kothrud", "Viman Nagar", "Hinjewadi", "Baner", "Shivaji Nagar"]),
    "Jaipur": (6, ["Malviya Nagar", "C Scheme", "Vaishali Nagar", "Mansarovar"]),
    "Lucknow": (6, ["Hazratganj", "Gomti Nagar", "Aliganj", "Indira Nagar"]),
    "Ahmedabad": (6, ["Navrangpura", "Satellite", "Maninagar", "Bopal"]),
    "Indore": (3, ["Vijay Nagar", "Palasia", "Rajwada"]),
    "Chandigarh": (2, ["Sector 17", "Sector 35", "Sector 22"]),
}
CATEGORIES = {  # category -> (weight, name patterns)
    "Restaurants": (16, ["{p} Kitchen", "{p} Dhaba", "Hotel {p}", "{p} Biryani House"]),
    "Cafes & Bakeries": (8, ["{p} Cafe", "{p} Bakery", "The {p} Coffee Co."]),
    "Medical & Pharmacy": (11, ["{p} Medicals", "{p} Pharmacy", "{p} Diagnostics"]),
    "Hospitals & Clinics": (8, ["{p} Clinic", "{p} Multispeciality Hospital", "{p} Dental Care"]),
    "Salons & Spa": (8, ["{p} Unisex Salon", "{p} Beauty Studio", "{p} Spa"]),
    "Gyms & Fitness": (6, ["{p} Fitness", "{p} Gym", "{p} Yoga Studio"]),
    "Education & Coaching": (9, ["{p} Coaching Classes", "{p} Academy", "{p} Computer Institute"]),
    "Electronics & Mobiles": (7, ["{p} Electronics", "{p} Mobile Point", "{p} Computers"]),
    "Grocery & Supermarkets": (8, ["{p} Super Mart", "{p} Kirana Store", "{p} Fresh Foods"]),
    "Clothing & Boutiques": (7, ["{p} Fashions", "{p} Boutique", "{p} Textiles"]),
    "Auto Services": (5, ["{p} Auto Works", "{p} Motors", "{p} Car Care"]),
    "Real Estate": (4, ["{p} Realty", "{p} Properties", "{p} Estates"]),
    "Banks & ATMs": (3, ["{p} Cooperative Bank", "{p} Finance"]),
}
PREFIX = ["Sri Balaji", "Sharma", "Gupta", "Royal", "Krishna", "Sai", "Annapurna", "Modern", "Classic",
          "Elite", "Green Leaf", "Lakshmi", "Ganesh", "New Star", "Golden", "Patel", "Reddy", "Iyer",
          "Khan", "Singh", "Verma", "Nair", "Mehta", "Bose", "Metro", "City Light", "Sunrise", "Aarav",
          "Ananya", "Navkar", "Shree", "Om", "Madhur", "Kapoor", "Desai", "Rao"]
SOURCES = [("Mock Justdial", 45), ("Mock Sulekha", 30), ("Mock Google Maps", 25)]


def wchoice(d):  # weighted choice from {key: (weight, ...)}
    keys = list(d)
    return random.choices(keys, weights=[d[k][0] for k in keys])[0]


def main(n: int = 600) -> None:
    rows, seen = [], set()
    while len(rows) < n:
        city = wchoice(CITIES)
        cat = wchoice(CATEGORIES)
        name = random.choice(CATEGORIES[cat][1]).format(p=random.choice(PREFIX))
        area = random.choice(CITIES[city][1])
        address = f"{random.randint(1, 250)}, {random.choice(['Main Road', 'MG Road', '2nd Cross', 'Market Street', 'Station Road'])}, {area}, {city}"
        source = random.choices([s for s, _ in SOURCES], weights=[w for _, w in SOURCES])[0]
        key = (name.lower(), city, address.lower(), source)
        if key in seen:
            continue
        seen.add(key)
        phone = "" if random.random() < 0.12 else f"+91 0{random.randint(1000, 9999)} {random.randint(10000, 99999)}"
        rows.append(dict(business_name=name, category=cat, city=city, address=address, phone=phone, source=source))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["business_name", "category", "city", "address", "phone", "source"])
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} mock listings to {OUT}")


if __name__ == "__main__":
    main()
