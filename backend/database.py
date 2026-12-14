"""MySQL connection helpers (PyMySQL). Settings come from environment / .env."""
from __future__ import annotations

import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor

load_dotenv(Path(__file__).resolve().parent / ".env")

DB_NAME = os.getenv("DB_NAME", "business_listings")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS listing_master (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    business_name VARCHAR(255) NOT NULL,
    category      VARCHAR(100) NOT NULL DEFAULT 'Uncategorized',
    city          VARCHAR(100) NOT NULL,
    address       VARCHAR(500) NOT NULL DEFAULT '',
    phone         VARCHAR(30)  NULL,
    source        VARCHAR(50)  NOT NULL,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    -- stops the same business being inserted twice when a load is re-run
    UNIQUE KEY uq_listing (business_name(100), city, address(150), source),
    KEY idx_city (city),
    KEY idx_category (category),
    KEY idx_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def _settings(with_db: bool = True) -> dict:
    cfg = dict(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False,
    )
    if with_db:
        cfg["database"] = DB_NAME
    return cfg


def get_connection() -> pymysql.connections.Connection:
    return pymysql.connect(**_settings())


def init_db() -> None:
    """Create the database and table if they do not exist yet."""
    server = pymysql.connect(**_settings(with_db=False))
    try:
        with server.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        server.commit()
    finally:
        server.close()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE_SQL)
        conn.commit()
    finally:
        conn.close()
