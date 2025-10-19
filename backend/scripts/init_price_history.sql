-- Initialize Price History Tables for Hybrid Storage
-- Run this script to enable long-term historical data persistence

-- =============================================================================
-- Token Price History Table
-- Stores individual token prices collected over time
-- =============================================================================

CREATE TABLE IF NOT EXISTS token_price_history (
    id BIGSERIAL PRIMARY KEY,
    token_id VARCHAR(50) NOT NULL,
    price_usd NUMERIC(24, 8) NOT NULL,
    volume_24h NUMERIC(24, 2),
    timestamp TIMESTAMP NOT NULL,
    source VARCHAR(50) NOT NULL DEFAULT 'xExchange',

    -- Ensure no duplicate entries
    CONSTRAINT unique_token_timestamp UNIQUE (token_id, timestamp)
);

-- Create indexes for fast time-range queries
CREATE INDEX IF NOT EXISTS idx_token_timestamp
ON token_price_history (token_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_timestamp_token
ON token_price_history (timestamp, token_id);

-- Index for source filtering (useful for multi-DEX)
CREATE INDEX IF NOT EXISTS idx_token_source
ON token_price_history (token_id, source);

COMMENT ON TABLE token_price_history IS
'Historical token prices collected from DEX APIs. Archived automatically from in-memory storage.';

COMMENT ON COLUMN token_price_history.token_id IS
'MultiversX token identifier (e.g., EGLD-000000, MEX-455c57)';

COMMENT ON COLUMN token_price_history.price_usd IS
'Token price in USD at the timestamp';

COMMENT ON COLUMN token_price_history.volume_24h IS
'24-hour trading volume in USD (if available)';

COMMENT ON COLUMN token_price_history.timestamp IS
'UTC timestamp when price was recorded';

COMMENT ON COLUMN token_price_history.source IS
'Data source: xExchange, JewelSwap, etc.';


-- =============================================================================
-- Pair Price History Table
-- Stores trading pair data including liquidity and volume
-- =============================================================================

CREATE TABLE IF NOT EXISTS pair_price_history (
    id BIGSERIAL PRIMARY KEY,
    pair_address VARCHAR(100) NOT NULL,
    token0_id VARCHAR(50) NOT NULL,
    token1_id VARCHAR(50) NOT NULL,
    token0_price_usd NUMERIC(24, 8) NOT NULL,
    token1_price_usd NUMERIC(24, 8) NOT NULL,
    tvl_usd NUMERIC(24, 2),
    volume_24h_usd NUMERIC(24, 2),
    timestamp TIMESTAMP NOT NULL,
    source VARCHAR(50) NOT NULL DEFAULT 'xExchange',

    -- Ensure no duplicate entries
    CONSTRAINT unique_pair_timestamp UNIQUE (pair_address, timestamp)
);

-- Create indexes for fast queries
CREATE INDEX IF NOT EXISTS idx_pair_timestamp
ON pair_price_history (pair_address, timestamp);

CREATE INDEX IF NOT EXISTS idx_pair_tokens
ON pair_price_history (token0_id, token1_id);

CREATE INDEX IF NOT EXISTS idx_timestamp_pair
ON pair_price_history (timestamp, pair_address);

COMMENT ON TABLE pair_price_history IS
'Historical trading pair data including prices, TVL, and volume.';

COMMENT ON COLUMN pair_price_history.pair_address IS
'Smart contract address of the liquidity pool';

COMMENT ON COLUMN pair_price_history.tvl_usd IS
'Total Value Locked in USD';

COMMENT ON COLUMN pair_price_history.volume_24h_usd IS
'24-hour trading volume in USD';


-- =============================================================================
-- Utility Views for Common Queries
-- =============================================================================

-- Latest price for each token
CREATE OR REPLACE VIEW latest_token_prices AS
SELECT DISTINCT ON (token_id)
    token_id,
    price_usd,
    volume_24h,
    timestamp,
    source
FROM token_price_history
ORDER BY token_id, timestamp DESC;

COMMENT ON VIEW latest_token_prices IS
'Most recent price for each token';


-- Daily price averages (useful for charts)
CREATE OR REPLACE VIEW daily_token_prices AS
SELECT
    token_id,
    DATE(timestamp) as date,
    AVG(price_usd) as avg_price,
    MIN(price_usd) as low_price,
    MAX(price_usd) as high_price,
    (ARRAY_AGG(price_usd ORDER BY timestamp))[1] as open_price,
    (ARRAY_AGG(price_usd ORDER BY timestamp DESC))[1] as close_price,
    COUNT(*) as data_points,
    source
FROM token_price_history
GROUP BY token_id, DATE(timestamp), source
ORDER BY date DESC;

COMMENT ON VIEW daily_token_prices IS
'Daily OHLC (Open-High-Low-Close) prices for each token';


-- =============================================================================
-- Data Retention Policy (Optional)
-- =============================================================================

-- Function to delete old data (run periodically if needed)
CREATE OR REPLACE FUNCTION cleanup_old_price_history(days_to_keep INTEGER DEFAULT 365)
RETURNS TABLE(deleted_tokens INTEGER, deleted_pairs INTEGER) AS $$
DECLARE
    cutoff_date TIMESTAMP;
    token_deleted INTEGER;
    pair_deleted INTEGER;
BEGIN
    cutoff_date := NOW() - (days_to_keep || ' days')::INTERVAL;

    -- Delete old token prices
    DELETE FROM token_price_history
    WHERE timestamp < cutoff_date;
    GET DIAGNOSTICS token_deleted = ROW_COUNT;

    -- Delete old pair prices
    DELETE FROM pair_price_history
    WHERE timestamp < cutoff_date;
    GET DIAGNOSTICS pair_deleted = ROW_COUNT;

    RETURN QUERY SELECT token_deleted, pair_deleted;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION cleanup_old_price_history IS
'Delete price history older than specified days (default: 365). Run: SELECT * FROM cleanup_old_price_history(365);';


-- =============================================================================
-- Verify Setup
-- =============================================================================

-- Check tables exist
SELECT
    tablename,
    schemaname
FROM pg_tables
WHERE tablename IN ('token_price_history', 'pair_price_history')
ORDER BY tablename;

-- Check indexes
SELECT
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename IN ('token_price_history', 'pair_price_history')
ORDER BY tablename, indexname;

-- Show table sizes (useful for monitoring)
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
    pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) AS table_size,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) AS index_size
FROM pg_tables
WHERE tablename IN ('token_price_history', 'pair_price_history')
ORDER BY tablename;

-- Success message
DO $$
BEGIN
    RAISE NOTICE '============================================';
    RAISE NOTICE 'Price History Tables Created Successfully!';
    RAISE NOTICE '============================================';
    RAISE NOTICE 'Tables: token_price_history, pair_price_history';
    RAISE NOTICE 'Views: latest_token_prices, daily_token_prices';
    RAISE NOTICE 'Function: cleanup_old_price_history(days)';
    RAISE NOTICE '';
    RAISE NOTICE 'Next Steps:';
    RAISE NOTICE '1. Update main.py to start hybrid_storage';
    RAISE NOTICE '2. Restart the application';
    RAISE NOTICE '3. Data will automatically archive every hour';
    RAISE NOTICE '============================================';
END $$;
