\# Business Listings Dashboard



A full-stack project that stores business listings in MySQL, serves them through a FastAPI backend, and shows

city, category and source reports as charts in a React dashboard.



\*\*Author:\*\* Kunwar Siddharth Singh

\*\*Demo video:\*\* \[paste your Loom or Drive link here]



!\[Dashboard](screenshots/dashboard.png)



\## Tech stack



| Layer | Technology |

|---|---|

| Frontend | React 18, Vite, Recharts |

| Backend API | FastAPI (Python), PyMySQL, Pydantic |

| Database | MySQL 8 (table `listing\_master`) |

| Data collection | Python + `requests` (OpenStreetMap Overpass API) |



\## Features



\- Bulk insert API with validation and duplicate protection

\- City-wise, category-wise and source-wise counts

\- Bar and donut charts

\- Searchable, paginated listings table



\## Folder structure



```

business-listings-dashboard/

├── backend/

│   ├── main.py                     # FastAPI app and endpoints

│   ├── database.py                 # MySQL connection and table creation

│   ├── requirements.txt

│   ├── .env.example                # copy to .env and add your MySQL password

│   └── scraper/

│       ├── osm\_scraper.py          # real data from OpenStreetMap

│       ├── generate\_sample\_data.py # 600 mock listings

│       └── load\_to\_api.py          # sends the CSV to the bulk insert API

├── frontend/                       # React dashboard (Vite)

├── database/

│   ├── schema.sql

│   └── listing\_master\_dump.sql     # database dump with 600 rows

├── data/listings.csv

├── screenshots/dashboard.png

└── README.md

```



\## Setup



You need Python 3.10+, Node.js 18+ and MySQL 8.



\### 1. Database

```bash

mysql -u root -p < database/listing\_master\_dump.sql

```

This creates the `business\_listings` database with 600 rows.



\### 2. Backend

```bash

cd backend

python -m venv .venv

\# Windows: .venv\\Scripts\\activate      Mac/Linux: source .venv/bin/activate

pip install -r requirements.txt

copy .env.example .env      # Mac/Linux: cp .env.example .env

```

Open `.env` and set `DB\_PASSWORD` to your MySQL password, then start the API:

```bash

uvicorn main:app --reload --port 8000

```

API docs: http://localhost:8000/docs



\### 3. Frontend

```bash

cd frontend

npm install

npm run dev

```

Dashboard: http://localhost:5173



\### 4. Load data (only if you skipped the dump)

With the API running, in `backend` with the venv active:

```bash

python scraper/generate\_sample\_data.py

python scraper/load\_to\_api.py

```



\## API endpoints



| Method | Endpoint | Purpose |

|---|---|---|

| POST | `/api/listings/bulk` | Bulk insert listings. Returns `received`, `inserted`, `skipped\_duplicates` |

| GET | `/api/dashboard/city-wise` | Count per city |

| GET | `/api/dashboard/category-wise` | Count per category |

| GET | `/api/dashboard/source-wise` | Count per source |

| GET | `/api/dashboard/summary` | Totals for the header |

| GET | `/api/listings?search=\&page=\&page\_size=` | Paginated listings |

| GET | `/api/health` | Database connection check |



\## Scraping approach



\- Google Maps, Justdial and Sulekha forbid automated scraping in their terms of service, so this project

&#x20; does not scrape them.

\- `backend/scraper/osm\_scraper.py` collects real listings from OpenStreetMap through the Overpass API, which

&#x20; is open (ODbL licence) and meant for programmatic use.

\- The bundled data in `data/listings.csv` and the SQL dump is \*\*mock data\*\*: 600 generated listings across

&#x20; 12 cities, 13 categories and 3 sources labelled "Mock ...". Names, addresses and phone numbers are invented.

&#x20; Phone numbers start with `+91 0`, which is not a valid number, so none belong to a real person.



\## Data quality



\- Whitespace is trimmed and blank values are treated as missing.

\- Missing category becomes `Uncategorized`; missing address becomes empty; phone stays `NULL`.

\- A unique key plus `INSERT IGNORE` stops duplicates when a load is run twice.



\## Challenges faced



1\. \*\*Scraping rules:\*\* big directories block and forbid scraping, so I used the OpenStreetMap API and

&#x20;  clearly-labelled mock data as a fallback.

2\. \*\*Duplicates:\*\* loading twice doubled the data until I added a unique key and `INSERT IGNORE`.

3\. \*\*Messy values:\*\* blanks and missing fields are cleaned in one place, the API model.

4\. \*\*Readable charts:\*\* 13 categories made an unreadable chart, so the dashboard shows the top 10 and groups

&#x20;  the rest as "Other".

5\. \*\*CORS:\*\* the React app (port 5173) and the API (port 8000) are different origins, so the API enables CORS.

6\. \*\*Local setup:\*\* `npm run dev` failed because of a wrong shell setting on my computer; I started Vite

&#x20;  directly with `node node\_modules\\vite\\bin\\vite.js`.

