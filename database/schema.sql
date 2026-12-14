-- Schema for the Business Listings Dashboard (MySQL 8 / MariaDB 10.5+)
-- The FastAPI app also creates this automatically on first start.
CREATE DATABASE IF NOT EXISTS business_listings
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE business_listings;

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
    UNIQUE KEY uq_listing (business_name(100), city, address(150), source),
    KEY idx_city (city),
    KEY idx_category (category),
    KEY idx_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
