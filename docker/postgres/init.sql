-- AeroPulse Global OLTP Schema (Ready for Sprint 2 Telegram Bot & Sprint 3 Debezium CDC)
-- Note: wal_level=logical is pre-enabled in docker-compose.yml for Debezium CDC.

CREATE SCHEMA IF NOT EXISTS app;

CREATE TABLE IF NOT EXISTS app.users (
    user_id         BIGINT PRIMARY KEY,          -- Telegram user ID
    username        VARCHAR(128),
    language_code   VARCHAR(10) NOT NULL DEFAULT 'vi',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS app.alert_subscriptions (
    subscription_id     BIGSERIAL PRIMARY KEY,
    user_id             BIGINT NOT NULL REFERENCES app.users(user_id) ON DELETE CASCADE,
    zone_id             VARCHAR(64) NOT NULL,
    city                VARCHAR(64) NOT NULL,
    pm25_threshold      NUMERIC(6, 2) NOT NULL DEFAULT 55.4,
    daily_digest_hour   SMALLINT NOT NULL DEFAULT 6 CHECK (daily_digest_hour BETWEEN 0 AND 23),
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, zone_id)
);

CREATE TABLE IF NOT EXISTS app.alert_deliveries (
    delivery_id         BIGSERIAL PRIMARY KEY,
    idempotency_key     VARCHAR(128) NOT NULL UNIQUE,
    user_id             BIGINT NOT NULL REFERENCES app.users(user_id) ON DELETE CASCADE,
    zone_id             VARCHAR(64) NOT NULL,
    alert_type          VARCHAR(32) NOT NULL,    -- 'spike_alert' | 'morning_digest'
    pm25_value          NUMERIC(8, 2),
    us_aqi              INTEGER,
    sent_at             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS app.user_feedback (
    feedback_id         BIGSERIAL PRIMARY KEY,
    delivery_id         BIGINT NOT NULL REFERENCES app.alert_deliveries(delivery_id) ON DELETE CASCADE,
    user_id             BIGINT NOT NULL,
    rating              VARCHAR(16) NOT NULL CHECK (rating IN ('helpful', 'inaccurate', 'too_late')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS app.user_events (
    event_id            BIGSERIAL PRIMARY KEY,
    user_id             BIGINT NOT NULL REFERENCES app.users(user_id) ON DELETE CASCADE,
    event_type          VARCHAR(48) NOT NULL,    -- 'bot_started' | 'language_selected' | 'zone_subscribed' | 'threshold_updated' | 'checked_now' | 'alert_sent' | 'feedback_submitted' | 'unsubscribed'
    zone_id             VARCHAR(64),
    metadata_json       TEXT NOT NULL DEFAULT '{}',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Full replica identity ensures Debezium CDC emits complete before/after row payloads on UPDATE/DELETE
ALTER TABLE app.users REPLICA IDENTITY FULL;
ALTER TABLE app.alert_subscriptions REPLICA IDENTITY FULL;
ALTER TABLE app.alert_deliveries REPLICA IDENTITY FULL;
ALTER TABLE app.user_feedback REPLICA IDENTITY FULL;
ALTER TABLE app.user_events REPLICA IDENTITY FULL;
