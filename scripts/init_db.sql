-- ArcticQuant Database Initialization Script

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS trade_calendar (
    cal_date DATE PRIMARY KEY,
    is_open BOOLEAN DEFAULT true,
    pretrade_date DATE,
    exchange VARCHAR(10) DEFAULT 'SSE'
);

INSERT INTO account (total_asset, available_cash)
SELECT 1000000.00, 1000000.00
WHERE NOT EXISTS (SELECT 1 FROM account LIMIT 1);
