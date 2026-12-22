"""Dual-Mode OLTP Repository (PostgreSQL for Docker/Neon/RDS CDC + SQLite fallback for local/CI).

Mirrors `docker/postgres/init.sql` 1-to-1:
  - users
  - alert_subscriptions
  - alert_deliveries (enforces unique `idempotency_key` for at-most-once alert delivery)
  - user_feedback    (powers Alert Precision & CTR in Product Analytics)
  - user_events      (append-only activation & retention funnel log)
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import structlog

from ingestion.config import Settings

logger = structlog.get_logger(__name__)


@dataclass(frozen=True)
class UserRecord:
    user_id: int
    username: str | None
    language_code: str


@dataclass(frozen=True)
class SubscriptionRecord:
    subscription_id: int
    user_id: int
    username: str | None
    language_code: str
    zone_id: str
    city: str
    pm25_threshold: float
    daily_digest_hour: int
    is_active: bool


SQLITE_DDL = """
CREATE TABLE IF NOT EXISTS users (
    user_id         INTEGER PRIMARY KEY,
    username        TEXT,
    language_code   TEXT NOT NULL DEFAULT 'vi',
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS alert_subscriptions (
    subscription_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    zone_id             TEXT NOT NULL,
    city                TEXT NOT NULL,
    pm25_threshold      REAL NOT NULL DEFAULT 35.0,
    daily_digest_hour   INTEGER NOT NULL DEFAULT 6 CHECK (daily_digest_hour BETWEEN 0 AND 23),
    is_active           INTEGER NOT NULL DEFAULT 1,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL,
    UNIQUE (user_id, zone_id)
);

CREATE TABLE IF NOT EXISTS alert_deliveries (
    delivery_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    idempotency_key     TEXT NOT NULL UNIQUE,
    user_id             INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    zone_id             TEXT NOT NULL,
    alert_type          TEXT NOT NULL,
    pm25_value          REAL,
    us_aqi              INTEGER,
    sent_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_feedback (
    feedback_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    delivery_id         INTEGER NOT NULL REFERENCES alert_deliveries(delivery_id) ON DELETE CASCADE,
    user_id             INTEGER NOT NULL,
    rating              TEXT NOT NULL CHECK (rating IN ('helpful', 'inaccurate', 'too_late')),
    created_at          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_events (
    event_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    event_type          TEXT NOT NULL,
    zone_id             TEXT,
    metadata_json       TEXT NOT NULL DEFAULT '{}',
    created_at          TEXT NOT NULL
);
"""


class OLTPRepository:
    """Unified OLTP persistence layer supporting PostgreSQL (with CDC schema `app`) and SQLite."""

    def __init__(self, database_url: str = "", sqlite_path: Path | None = None) -> None:
        self.database_url = database_url.strip()
        self.is_postgres = self.database_url.startswith(("postgres://", "postgresql://"))
        self.sqlite_path = sqlite_path or Path("data/oltp/aeropulse_app.db").resolve()
        self._init_schema()

    @classmethod
    def from_settings(cls, settings: Settings) -> OLTPRepository:
        return cls(
            database_url=settings.database_url,
            sqlite_path=settings.oltp_sqlite_path,
        )

    def _connect_sqlite(self) -> sqlite3.Connection:
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.sqlite_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _connect_postgres(self):
        import psycopg

        return psycopg.connect(self.database_url)

    def _init_schema(self) -> None:
        if self.is_postgres:
            ddl_path = Path(__file__).resolve().parent.parent / "docker" / "postgres" / "init.sql"
            ddl = ddl_path.read_text(encoding="utf-8")
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute(ddl)
                conn.commit()
            logger.info("oltp_initialized", backend="postgres")
        else:
            with self._connect_sqlite() as conn:
                conn.executescript(SQLITE_DDL)
                conn.commit()
            logger.info("oltp_initialized", backend="sqlite", path=str(self.sqlite_path))

    # ------------------------------------------------------------------
    # Users & Funnel Events
    # ------------------------------------------------------------------

    def upsert_user(
        self,
        user_id: int,
        username: str | None = None,
        language_code: str | None = None,
    ) -> UserRecord:
        now = datetime.now(UTC)
        lang = language_code if language_code in {"vi", "en"} else None

        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app.users (user_id, username, language_code, created_at, updated_at)
                    VALUES (%s, %s, COALESCE(%s, 'vi'), %s, %s)
                    ON CONFLICT (user_id) DO UPDATE SET
                        username = COALESCE(EXCLUDED.username, app.users.username),
                        language_code = COALESCE(%s, app.users.language_code),
                        updated_at = EXCLUDED.updated_at
                    RETURNING user_id, username, language_code
                    """,
                    (user_id, username, lang, now, now, lang),
                )
                row = cur.fetchone()
                conn.commit()
                return UserRecord(user_id=row[0], username=row[1], language_code=row[2])

        now_iso = now.isoformat()
        with self._connect_sqlite() as conn:
            existing = conn.execute(
                "SELECT user_id, username, language_code FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            if existing is None:
                final_lang = lang or "vi"
                conn.execute(
                    """
                    INSERT INTO users (user_id, username, language_code, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (user_id, username, final_lang, now_iso, now_iso),
                )
                conn.commit()
                return UserRecord(user_id=user_id, username=username, language_code=final_lang)

            final_user = username if username is not None else existing["username"]
            final_lang = lang if lang is not None else existing["language_code"]
            conn.execute(
                """
                UPDATE users SET username = ?, language_code = ?, updated_at = ?
                WHERE user_id = ?
                """,
                (final_user, final_lang, now_iso, user_id),
            )
            conn.commit()
            return UserRecord(user_id=user_id, username=final_user, language_code=final_lang)

    def get_user(self, user_id: int) -> UserRecord | None:
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    "SELECT user_id, username, language_code FROM app.users WHERE user_id = %s",
                    (user_id,),
                )
                row = cur.fetchone()
                return UserRecord(row[0], row[1], row[2]) if row else None

        with self._connect_sqlite() as conn:
            row = conn.execute(
                "SELECT user_id, username, language_code FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            return (
                UserRecord(row["user_id"], row["username"], row["language_code"]) if row else None
            )

    def log_event(
        self,
        user_id: int,
        event_type: str,
        zone_id: str | None = None,
        metadata: dict[str, Any] | None = None,
        created_at: datetime | None = None,
    ) -> None:
        ts = (created_at or datetime.now(UTC)).astimezone(UTC)
        meta_json = json.dumps(metadata or {}, sort_keys=True)

        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app.user_events
                        (user_id, event_type, zone_id, metadata_json, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (user_id, event_type, zone_id, meta_json, ts),
                )
                conn.commit()
            return

        with self._connect_sqlite() as conn:
            conn.execute(
                """
                INSERT INTO user_events (user_id, event_type, zone_id, metadata_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (user_id, event_type, zone_id, meta_json, ts.isoformat()),
            )
            conn.commit()

    # ------------------------------------------------------------------
    # Subscriptions (OLTP State -> Captured by Debezium CDC in Sprint 3)
    # ------------------------------------------------------------------

    def upsert_subscription(
        self,
        user_id: int,
        zone_id: str,
        city: str,
        pm25_threshold: float = 35.0,
        daily_digest_hour: int = 6,
    ) -> int:
        now = datetime.now(UTC)
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app.alert_subscriptions (
                        user_id, zone_id, city, pm25_threshold,
                        daily_digest_hour, is_active, created_at, updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, TRUE, %s, %s)
                    ON CONFLICT (user_id, zone_id) DO UPDATE SET
                        city = EXCLUDED.city,
                        pm25_threshold = EXCLUDED.pm25_threshold,
                        daily_digest_hour = EXCLUDED.daily_digest_hour,
                        is_active = TRUE,
                        updated_at = EXCLUDED.updated_at
                    RETURNING subscription_id
                    """,
                    (user_id, zone_id, city, pm25_threshold, daily_digest_hour, now, now),
                )
                sub_id = int(cur.fetchone()[0])
                conn.commit()
                return sub_id

        now_iso = now.isoformat()
        with self._connect_sqlite() as conn:
            existing = conn.execute(
                "SELECT subscription_id FROM alert_subscriptions WHERE user_id = ? AND zone_id = ?",
                (user_id, zone_id),
            ).fetchone()
            if existing is None:
                cur = conn.execute(
                    """
                    INSERT INTO alert_subscriptions (
                        user_id, zone_id, city, pm25_threshold,
                        daily_digest_hour, is_active, created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (user_id, zone_id, city, pm25_threshold, daily_digest_hour, now_iso, now_iso),
                )
                conn.commit()
                return int(cur.lastrowid)

            conn.execute(
                """
                UPDATE alert_subscriptions
                SET city = ?, pm25_threshold = ?, daily_digest_hour = ?,
                    is_active = 1, updated_at = ?
                WHERE subscription_id = ?
                """,
                (city, pm25_threshold, daily_digest_hour, now_iso, existing["subscription_id"]),
            )
            conn.commit()
            return int(existing["subscription_id"])

    def update_user_threshold(self, user_id: int, pm25_threshold: float) -> int:
        now = datetime.now(UTC)
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE app.alert_subscriptions
                    SET pm25_threshold = %s, updated_at = %s
                    WHERE user_id = %s AND is_active = TRUE
                    """,
                    (pm25_threshold, now, user_id),
                )
                updated = cur.rowcount
                conn.commit()
                return updated

        with self._connect_sqlite() as conn:
            cur = conn.execute(
                """
                UPDATE alert_subscriptions
                SET pm25_threshold = ?, updated_at = ?
                WHERE user_id = ? AND is_active = 1
                """,
                (pm25_threshold, now.isoformat(), user_id),
            )
            conn.commit()
            return cur.rowcount

    def deactivate_user_subscriptions(self, user_id: int) -> int:
        now = datetime.now(UTC)
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE app.alert_subscriptions
                    SET is_active = FALSE, updated_at = %s
                    WHERE user_id = %s AND is_active = TRUE
                    """,
                    (now, user_id),
                )
                count = cur.rowcount
                conn.commit()
                return count

        with self._connect_sqlite() as conn:
            cur = conn.execute(
                """
                UPDATE alert_subscriptions
                SET is_active = 0, updated_at = ?
                WHERE user_id = ? AND is_active = 1
                """,
                (now.isoformat(), user_id),
            )
            conn.commit()
            return cur.rowcount

    def list_active_subscriptions(self, user_id: int | None = None) -> list[SubscriptionRecord]:
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                if user_id is not None:
                    cur.execute(
                        """
                        SELECT s.subscription_id, s.user_id, u.username, u.language_code,
                               s.zone_id, s.city, s.pm25_threshold, s.daily_digest_hour, s.is_active
                        FROM app.alert_subscriptions s
                        JOIN app.users u ON s.user_id = u.user_id
                        WHERE s.is_active = TRUE AND s.user_id = %s
                        ORDER BY s.subscription_id
                        """,
                        (user_id,),
                    )
                else:
                    cur.execute(
                        """
                        SELECT s.subscription_id, s.user_id, u.username, u.language_code,
                               s.zone_id, s.city, s.pm25_threshold, s.daily_digest_hour, s.is_active
                        FROM app.alert_subscriptions s
                        JOIN app.users u ON s.user_id = u.user_id
                        WHERE s.is_active = TRUE
                        ORDER BY s.subscription_id
                        """
                    )
                rows = cur.fetchall()
                return [
                    SubscriptionRecord(
                        subscription_id=int(r[0]),
                        user_id=int(r[1]),
                        username=r[2],
                        language_code=r[3],
                        zone_id=r[4],
                        city=r[5],
                        pm25_threshold=float(r[6]),
                        daily_digest_hour=int(r[7]),
                        is_active=bool(r[8]),
                    )
                    for r in rows
                ]

        with self._connect_sqlite() as conn:
            query = """
                SELECT s.subscription_id, s.user_id, u.username, u.language_code,
                       s.zone_id, s.city, s.pm25_threshold, s.daily_digest_hour, s.is_active
                FROM alert_subscriptions s
                JOIN users u ON s.user_id = u.user_id
                WHERE s.is_active = 1
            """
            params: tuple[Any, ...] = ()
            if user_id is not None:
                query += " AND s.user_id = ?"
                params = (user_id,)
            query += " ORDER BY s.subscription_id"
            rows = conn.execute(query, params).fetchall()
            return [
                SubscriptionRecord(
                    subscription_id=int(r["subscription_id"]),
                    user_id=int(r["user_id"]),
                    username=r["username"],
                    language_code=r["language_code"],
                    zone_id=r["zone_id"],
                    city=r["city"],
                    pm25_threshold=float(r["pm25_threshold"]),
                    daily_digest_hour=int(r["daily_digest_hour"]),
                    is_active=bool(r["is_active"]),
                )
                for r in rows
            ]

    # ------------------------------------------------------------------
    # Idempotent Alert Deliveries & Feedback
    # ------------------------------------------------------------------

    def has_recent_alert(
        self,
        user_id: int,
        zone_id: str,
        alert_type: str,
        cooldown_hours: int,
        now_utc: datetime | None = None,
    ) -> bool:
        cutoff = (now_utc or datetime.now(UTC)).astimezone(UTC) - timedelta(hours=cooldown_hours)
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 1 FROM app.alert_deliveries
                    WHERE user_id = %s AND zone_id = %s AND alert_type = %s AND sent_at >= %s
                    LIMIT 1
                    """,
                    (user_id, zone_id, alert_type, cutoff),
                )
                return cur.fetchone() is not None

        with self._connect_sqlite() as conn:
            row = conn.execute(
                """
                SELECT 1 FROM alert_deliveries
                WHERE user_id = ? AND zone_id = ? AND alert_type = ? AND sent_at >= ?
                LIMIT 1
                """,
                (user_id, zone_id, alert_type, cutoff.isoformat()),
            ).fetchone()
            return row is not None

    def try_record_delivery(
        self,
        idempotency_key: str,
        user_id: int,
        zone_id: str,
        alert_type: str,
        pm25_value: float | None,
        us_aqi: int | None,
        sent_at: datetime | None = None,
    ) -> int | None:
        """Atomically insert delivery row; returns delivery_id if new, or None if duplicate."""
        ts = (sent_at or datetime.now(UTC)).astimezone(UTC)
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app.alert_deliveries
                        (idempotency_key, user_id, zone_id, alert_type, pm25_value, us_aqi, sent_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (idempotency_key) DO NOTHING
                    RETURNING delivery_id
                    """,
                    (idempotency_key, user_id, zone_id, alert_type, pm25_value, us_aqi, ts),
                )
                row = cur.fetchone()
                conn.commit()
                return int(row[0]) if row else None

        with self._connect_sqlite() as conn:
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO alert_deliveries
                    (idempotency_key, user_id, zone_id, alert_type, pm25_value, us_aqi, sent_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (idempotency_key, user_id, zone_id, alert_type, pm25_value, us_aqi, ts.isoformat()),
            )
            conn.commit()
            if cur.rowcount == 0:
                return None
            return int(cur.lastrowid)

    def record_feedback(self, delivery_id: int, user_id: int, rating: str) -> int:
        if rating not in {"helpful", "inaccurate", "too_late"}:
            raise ValueError(f"Unsupported feedback rating: {rating}")
        now = datetime.now(UTC)

        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO app.user_feedback (delivery_id, user_id, rating, created_at)
                    VALUES (%s, %s, %s, %s)
                    RETURNING feedback_id
                    """,
                    (delivery_id, user_id, rating, now),
                )
                fid = int(cur.fetchone()[0])
                conn.commit()
                return fid

        with self._connect_sqlite() as conn:
            cur = conn.execute(
                """
                INSERT INTO user_feedback (delivery_id, user_id, rating, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (delivery_id, user_id, rating, now.isoformat()),
            )
            conn.commit()
            return int(cur.lastrowid)

    def get_summary_counts(self) -> dict[str, int]:
        tables = [
            "users",
            "alert_subscriptions",
            "alert_deliveries",
            "user_feedback",
            "user_events",
        ]
        counts: dict[str, int] = {}
        if self.is_postgres:
            with self._connect_postgres() as conn, conn.cursor() as cur:
                for t in tables:
                    cur.execute(f"SELECT COUNT(*) FROM app.{t}")
                    counts[t] = int(cur.fetchone()[0])
            return counts

        with self._connect_sqlite() as conn:
            for t in tables:
                counts[t] = int(conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
        return counts
