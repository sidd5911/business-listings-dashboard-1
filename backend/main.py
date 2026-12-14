"""Business Listings API (FastAPI + MySQL).

Run:  uvicorn main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Iterator, List, Optional

import pymysql
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from database import get_connection, init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()  # creates database + table on first start
    yield


app = FastAPI(title="Business Listings API", version="1.0.0", lifespan=lifespan)

origins = [o.strip() for o in os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])


def get_db() -> Iterator[pymysql.connections.Connection]:
    try:
        conn = get_connection()
    except pymysql.MySQLError as exc:
        raise HTTPException(503, f"Cannot connect to MySQL: {exc}") from exc
    try:
        yield conn
    finally:
        conn.close()


# ----------------------------------------------------------------- schemas
class ListingIn(BaseModel):
    business_name: str = Field(min_length=1, max_length=255)
    category: Optional[str] = Field(default=None, max_length=100)
    city: str = Field(min_length=1, max_length=100)
    address: Optional[str] = Field(default=None, max_length=500)
    phone: Optional[str] = Field(default=None, max_length=30)
    source: str = Field(min_length=1, max_length=50)

    @field_validator("*", mode="before")
    @classmethod
    def clean_text(cls, v):
        """Trim spaces and turn blank strings into None."""
        if isinstance(v, str):
            v = " ".join(v.split())
            return v or None
        return v


class BulkInsertRequest(BaseModel):
    listings: List[ListingIn] = Field(min_length=1, max_length=5000)


class BulkInsertResponse(BaseModel):
    received: int
    inserted: int
    skipped_duplicates: int


class CountItem(BaseModel):
    label: str
    count: int


# --------------------------------------------------------------- endpoints
@app.get("/api/health", tags=["system"])
def health(conn=Depends(get_db)):
    with conn.cursor() as cur:
        cur.execute("SELECT 1 AS ok")
    return {"status": "ok"}


@app.post("/api/listings/bulk", response_model=BulkInsertResponse, status_code=201, tags=["listings"])
def insert_listings(payload: BulkInsertRequest, conn=Depends(get_db)):
    """Bulk insert scraped listings. Exact duplicates are skipped, not errored."""
    rows = [
        (x.business_name, x.category or "Uncategorized", x.city, x.address or "", x.phone, x.source)
        for x in payload.listings
    ]
    sql = ("INSERT IGNORE INTO listing_master "
           "(business_name, category, city, address, phone, source) VALUES (%s,%s,%s,%s,%s,%s)")
    try:
        with conn.cursor() as cur:
            cur.executemany(sql, rows)
            inserted = cur.rowcount
        conn.commit()
    except pymysql.MySQLError as exc:
        conn.rollback()
        raise HTTPException(500, f"Insert failed: {exc}") from exc
    return BulkInsertResponse(received=len(rows), inserted=inserted, skipped_duplicates=len(rows) - inserted)


def _group_count(conn, column: str, limit: Optional[int]) -> List[dict]:
    # `column` is always a fixed literal from the endpoints below (never user input)
    sql = (f"SELECT {column} AS label, COUNT(*) AS count FROM listing_master "
           f"GROUP BY {column} ORDER BY count DESC, label ASC")
    params: tuple = ()
    if limit:
        sql += " LIMIT %s"
        params = (limit,)
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


@app.get("/api/dashboard/city-wise", response_model=List[CountItem], tags=["dashboard"])
def city_wise(limit: Optional[int] = Query(None, ge=1, le=500), conn=Depends(get_db)):
    return _group_count(conn, "city", limit)


@app.get("/api/dashboard/category-wise", response_model=List[CountItem], tags=["dashboard"])
def category_wise(limit: Optional[int] = Query(None, ge=1, le=500), conn=Depends(get_db)):
    return _group_count(conn, "category", limit)


@app.get("/api/dashboard/source-wise", response_model=List[CountItem], tags=["dashboard"])
def source_wise(limit: Optional[int] = Query(None, ge=1, le=500), conn=Depends(get_db)):
    return _group_count(conn, "source", limit)


@app.get("/api/dashboard/summary", tags=["dashboard"])
def summary(conn=Depends(get_db)):
    with conn.cursor() as cur:
        cur.execute("""SELECT COUNT(*) AS total_listings,
                              COUNT(DISTINCT city) AS cities,
                              COUNT(DISTINCT category) AS categories,
                              COUNT(DISTINCT source) AS sources,
                              SUM(phone IS NOT NULL) AS with_phone
                       FROM listing_master""")
        row = cur.fetchone()
    return {k: int(v or 0) for k, v in row.items()}


@app.get("/api/listings", tags=["listings"])
def list_listings(
    search: Optional[str] = Query(None, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    conn=Depends(get_db),
):
    """Paginated listing browser (search by name, category or city)."""
    where, params = "", []
    if search:
        like = f"%{search}%"
        where = "WHERE business_name LIKE %s OR category LIKE %s OR city LIKE %s"
        params = [like, like, like]
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) AS n FROM listing_master {where}", params)
        total = cur.fetchone()["n"]
        cur.execute(
            f"SELECT id, business_name, category, city, address, phone, source, created_at "
            f"FROM listing_master {where} ORDER BY id DESC LIMIT %s OFFSET %s",
            params + [page_size, (page - 1) * page_size],
        )
        items = cur.fetchall()
    for it in items:
        it["created_at"] = it["created_at"].isoformat()
    return {"total": total, "page": page, "page_size": page_size, "items": items}
