

# 📊 Business Listings Dashboard

**Store business listings in MySQL, serve them with FastAPI, and explore them in a clean React dashboard.**

![React](https://img.shields.io/badge/Frontend-React_18-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/Database-MySQL-4479A1?logo=mysql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Vite](https://img.shields.io/badge/Built_with-Vite-646CFF?logo=vite&logoColor=white)

### ▶️ [Watch the 3–5 minute demo video](PASTE_YOUR_VIDEO_LINK_HERE)

[![Dashboard preview](screenshots/dashboard.png)](PASTE_YOUR_VIDEO_LINK_HERE)

*Click the picture to watch the demo.*

</div>

---

## 📑 Contents

- [What this project does](#-what-this-project-does)
- [Screenshots](#-screenshots)
- [Quick start](#-quick-start)
- [Project links](#-project-links)
- [API endpoints](#-api-endpoints)
- [How the data was collected](#-how-the-data-was-collected)
- [Database design](#-database-design)
- [Folder structure](#-folder-structure)
- [Challenges faced](#-challenges-faced)
- [Tech stack](#-tech-stack)

---

## ✨ What this project does

This is a full-stack data project with four parts:

1. **Collect** business listings (name, category, city, address, phone, source).
2. **Store** them in a MySQL table called `listing_master`.
3. **Serve** them through a FastAPI backend with report endpoints.
4. **Show** them in a React dashboard with charts and a searchable table.

| Feature | Details |
|---|---|
| 📈 Charts | Bar chart by city, bar chart by category, donut chart by source |
| 🔎 Search | Search listings by name, category or city, with pages |
| 🛡️ Clean data | API trims spaces, handles blank values and rejects bad input |
| ♻️ No duplicates | Loading the same data twice inserts nothing new |
| 📚 Auto docs | Interactive API page at `/docs` |

---

## 🖼️ Screenshots

### Dashboard (React)
![Dashboard](screenshots/dashboard.png)

### API documentation (FastAPI)
![API docs](screenshots/api-docs.png)

---

## 🚀 Quick start

**You need:** Python 3.10+, Node.js 18+ and MySQL 8.

### 1️⃣ Database
```bash
mysql -u root -p < database/listing_master_dump.sql
```
This creates the `business_listings` database with **600 rows** already loaded.

### 2️⃣ Backend (API)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```
Open `.env` and set `DB_PASSWORD` to your MySQL password, then start the API:
```bash
uvicorn main:app --reload --port 8000
```

### 3️⃣ Frontend (dashboard)
Open a **second** terminal:
```bash
cd frontend
npm install
npm run dev
```

### 4️⃣ Open the app

| What | Link (works on your computer after the steps above) |
|---|---|
| 📊 Dashboard (frontend) | http://localhost:5173 |
| ⚙️ API documentation (backend) | http://localhost:8000/docs |
| 🔢 Totals (example endpoint) | http://localhost:8000/api/dashboard/summary |

> These links point to your own computer, so they only open **after** you run the project.
> To see it without installing anything, use the screenshots above or the demo video.

---

## 🔗 Project links

| | |
|---|---|
| 🎥 Demo video | [Watch here](PASTE_YOUR_VIDEO_LINK_HERE) |
| 💻 Source code | https://github.com/YOUR_USERNAME/business-listings-dashboard |
| 🗄️ Database dump | [`database/listing_master_dump.sql`](database/listing_master_dump.sql) |
| 🧱 Table schema | [`database/schema.sql`](database/schema.sql) |
| 🎨 Frontend code | [`frontend/`](frontend) |
| ⚙️ Backend code | [`backend/`](backend) |

---

## 🔌 API endpoints

| Method | Endpoint | What it does |
|---|---|---|
| `POST` | `/api/listings/bulk` | Bulk insert listings. Returns `received`, `inserted`, `skipped_duplicates` |
| `GET` | `/api/dashboard/city-wise` | Business count per city |
| `GET` | `/api/dashboard/category-wise` | Business count per category |
| `GET` | `/api/dashboard/source-wise` | Business count per source |
| `GET` | `/api/dashboard/summary` | Totals shown at the top of the dashboard |
| `GET` | `/api/listings?search=&page=&page_size=` | Paginated, searchable listings |
| `GET` | `/api/health` | Checks the database connection |

**Example: bulk insert**
```json
POST /api/listings/bulk
{
  "listings": [
    {
      "business_name": "Sharma Sweets",
      "category": "Restaurants",
      "city": "Delhi",
      "address": "12, Main Road, Karol Bagh, Delhi",
      "phone": "+91 11 2345 6789",
      "source": "OpenStreetMap"
    }
  ]
}
```
**Response**
```json
{ "received": 1, "inserted": 1, "skipped_duplicates": 0 }
```

**Example: city-wise counts**
```json
[ { "label": "Bengaluru", "count": 91 }, { "label": "Delhi", "count": 78 } ]
```

---

## 🕸️ How the data was collected

- **Google Maps, Justdial and Sulekha forbid automated scraping** in their terms of service, so this project
  does **not** scrape them.
- [`backend/scraper/osm_scraper.py`](backend/scraper/osm_scraper.py) collects **real listings from
  OpenStreetMap** using the Overpass API, which is open (ODbL licence) and made for programs. It searches shops
  and amenities (restaurants, banks, pharmacies and more) in each city, removes duplicates, waits between
  requests and saves a CSV.
- The data included in this repository (`data/listings.csv` and the SQL dump) is **mock sample data**:
  600 generated listings across 12 cities, 13 categories and 3 sources labelled `Mock ...`. Names, addresses
  and phone numbers are invented. Phone numbers start with `+91 0`, which is not a valid number, so none can
  belong to a real person.
- To replace the sample data with real data:
```bash
cd backend
python scraper/osm_scraper.py      # saves data/listings.csv
python scraper/load_to_api.py      # sends it to the API (API must be running)
```

*Data from OpenStreetMap is © OpenStreetMap contributors, licensed under ODbL.*

---

## 🗄️ Database design

Table: **`listing_master`**

| Column | Type | Notes |
|---|---|---|
| `id` | INT, primary key | auto increment |
| `business_name` | VARCHAR(255) | required |
| `category` | VARCHAR(100) | defaults to `Uncategorized` |
| `city` | VARCHAR(100) | required |
| `address` | VARCHAR(500) | empty if unknown |
| `phone` | VARCHAR(30) | `NULL` if unavailable |
| `source` | VARCHAR(50) | where the listing came from |
| `created_at` | TIMESTAMP | set automatically |

A unique key on `(business_name, city, address, source)` together with `INSERT IGNORE` stops duplicates.
Indexes on `city`, `category` and `source` keep the report queries fast.

---

## 📁 Folder structure

```
business-listings-dashboard/
├── backend/
│   ├── main.py                      # FastAPI app and endpoints
│   ├── database.py                  # MySQL connection and table creation
│   ├── requirements.txt
│   ├── .env.example                 # copy to .env and add your password
│   └── scraper/
│       ├── osm_scraper.py           # real data from OpenStreetMap
│       ├── generate_sample_data.py  # 600 mock listings
│       └── load_to_api.py           # sends the CSV to the API
├── frontend/
│   ├── package.json
│   └── src/
│       ├── App.jsx                  # page layout
│       ├── api.js                   # calls to the backend
│       └── components/
│           ├── Charts.jsx           # bar and donut charts
│           └── ListingsTable.jsx    # search and pages
├── database/
│   ├── schema.sql
│   └── listing_master_dump.sql      # 600 rows
├── data/listings.csv
├── screenshots/
└── README.md
```

---

## 🧩 Challenges faced

| Challenge | How I solved it |
|---|---|
| **Scraping rules:** big directories block and forbid scraping | Used the open OpenStreetMap API, plus clearly-labelled mock data as a fallback |
| **Duplicates:** loading twice doubled the data | Added a unique key and `INSERT IGNORE`; a second load now inserts 0 rows |
| **Messy values:** blanks and missing fields | Cleaned in one place, the API validation model, so every source is treated the same |
| **Unreadable chart:** 13 categories were too many | Show the top 10 and group the rest as "Other" |
| **CORS errors:** React (port 5173) and API (port 8000) are different origins | Enabled CORS in FastAPI for the frontend address |
| **`npm run dev` failed** because of a wrong shell setting on my computer | Started Vite directly with `node node_modules\vite\bin\vite.js` |

---

## 🛠️ Tech stack

| Layer | Tools |
|---|---|
| Frontend | React 18, Vite, Recharts |
| Backend | FastAPI, Uvicorn, PyMySQL, Pydantic |
| Database | MySQL 8 |
| Data collection | Python, Requests, OpenStreetMap Overpass API |

---

<div align="center">

**Made by Kunwar Siddharth Singh**

</div>
