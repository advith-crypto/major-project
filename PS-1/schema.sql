-- ============================================================
-- AgriSense MySQL Schema
-- Run this once in MySQL Workbench before starting the server
-- ============================================================

CREATE DATABASE IF NOT EXISTS agrisense;

USE agrisense;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id            VARCHAR(36)  PRIMARY KEY,
    name          VARCHAR(255) NOT NULL,
    email         VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(64)  NOT NULL,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    recommendations_count INT  DEFAULT 0,
    phone         VARCHAR(20)  DEFAULT NULL,
    farm_name     VARCHAR(255) DEFAULT NULL
);

-- Recommendation history table
CREATE TABLE IF NOT EXISTS history (
    id           VARCHAR(36)  PRIMARY KEY,
    user_id      VARCHAR(36)  NOT NULL,
    timestamp    DATETIME     NOT NULL,
    inputs       JSON         NOT NULL,
    winner       VARCHAR(100),
    winner_score FLOAT,
    ranking      JSON,
    weather      JSON,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
