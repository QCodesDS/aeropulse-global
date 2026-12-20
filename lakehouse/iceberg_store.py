"""Apache Iceberg v2 Lakehouse Storage Layer (Dual-Mode: Local / MinIO S3 / AWS S3).

Manages 3 Medallion & Governance tables inside namespace `aeropulse`:
  1. aeropulse.bronze_telemetry_raw       (immutable raw API JSON snapshots)
  2. aeropulse.silver_telemetry_clean     (contract-validated, idempotently deduplicated)
  3. aeropulse.quarantine_telemetry_errors (dead-letter records with failure diagnostics)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import duckdb
import pyarrow as pa
import structlog
from pyiceberg.catalog import Catalog, load_catalog
from pyiceberg.exceptions import NamespaceAlreadyExistsError
from pyiceberg.expressions import In
from pyiceberg.partitioning import PartitionField, PartitionSpec
from pyiceberg.schema import Schema
from pyiceberg.table import Table
from pyiceberg.transforms import IdentityTransform
from pyiceberg.types import (
    BooleanType,
    DateType,
    DoubleType,
    LongType,
    NestedField,
    StringType,
    TimestamptzType,
)

from ingestion.config import Settings
from ingestion.contracts import BronzePayloadRecord, QuarantineRecord, TelemetryRecord

logger = structlog.get_logger(__name__)

NAMESPACE = "aeropulse"
BRONZE_TABLE = f"{NAMESPACE}.bronze_telemetry_raw"
SILVER_TABLE = f"{NAMESPACE}.silver_telemetry_clean"
QUARANTINE_TABLE = f"{NAMESPACE}.quarantine_telemetry_errors"

# ---------------------------------------------------------------------------
# Iceberg & Arrow Schemas (Explicit microsecond UTC timestamps for Iceberg v2)
# ---------------------------------------------------------------------------

BRONZE_ICEBERG_SCHEMA = Schema(
    NestedField(1, "bronze_id", StringType(), required=True),
    NestedField(2, "source", StringType(), required=True),
    NestedField(3, "zone_id", StringType(), required=True),
    NestedField(4, "city", StringType(), required=True),
    NestedField(5, "observed_date", DateType(), required=True),
    NestedField(6, "payload_json", StringType(), required=True),
    NestedField(7, "ingested_at_utc", TimestamptzType(), required=True),
    NestedField(8, "batch_id", StringType(), required=True),
)

BRONZE_ARROW_SCHEMA = pa.schema(
    [
        pa.field("bronze_id", pa.string(), nullable=False),
        pa.field("source", pa.string(), nullable=False),
        pa.field("zone_id", pa.string(), nullable=False),
        pa.field("city", pa.string(), nullable=False),
        pa.field("observed_date", pa.date32(), nullable=False),
        pa.field("payload_json", pa.string(), nullable=False),
        pa.field("ingested_at_utc", pa.timestamp("us", tz="UTC"), nullable=False),
        pa.field("batch_id", pa.string(), nullable=False),
    ]
)

SILVER_ICEBERG_SCHEMA = Schema(
    NestedField(1, "record_id", StringType(), required=True),
    NestedField(2, "source", StringType(), required=True),
    NestedField(3, "zone_id", StringType(), required=True),
    NestedField(4, "city", StringType(), required=True),
    NestedField(5, "district", StringType(), required=True),
    NestedField(6, "country_code", StringType(), required=True),
    NestedField(7, "latitude", DoubleType(), required=True),
    NestedField(8, "longitude", DoubleType(), required=True),
    NestedField(9, "observed_at_utc", TimestamptzType(), required=True),
    NestedField(10, "observed_date", DateType(), required=True),
    NestedField(11, "pm25", DoubleType(), required=False),
    NestedField(12, "pm10", DoubleType(), required=False),
    NestedField(13, "us_aqi", LongType(), required=False),
    NestedField(14, "eu_aqi", LongType(), required=False),
    NestedField(15, "no2", DoubleType(), required=False),
    NestedField(16, "ozone", DoubleType(), required=False),
    NestedField(17, "temperature_c", DoubleType(), required=False),
    NestedField(18, "relative_humidity_pct", DoubleType(), required=False),
    NestedField(19, "wind_speed_kmh", DoubleType(), required=False),
    NestedField(20, "precipitation_mm", DoubleType(), required=False),
    NestedField(21, "is_forecast", BooleanType(), required=True),
    NestedField(22, "ingested_at_utc", TimestamptzType(), required=True),
    NestedField(23, "batch_id", StringType(), required=True),
)

SILVER_ARROW_SCHEMA = pa.schema(
    [
        pa.field("record_id", pa.string(), nullable=False),
        pa.field("source", pa.string(), nullable=False),
        pa.field("zone_id", pa.string(), nullable=False),
        pa.field("city", pa.string(), nullable=False),
        pa.field("district", pa.string(), nullable=False),
        pa.field("country_code", pa.string(), nullable=False),
        pa.field("latitude", pa.float64(), nullable=False),
        pa.field("longitude", pa.float64(), nullable=False),
        pa.field("observed_at_utc", pa.timestamp("us", tz="UTC"), nullable=False),
        pa.field("observed_date", pa.date32(), nullable=False),
        pa.field("pm25", pa.float64(), nullable=True),
        pa.field("pm10", pa.float64(), nullable=True),
        pa.field("us_aqi", pa.int64(), nullable=True),
        pa.field("eu_aqi", pa.int64(), nullable=True),
        pa.field("no2", pa.float64(), nullable=True),
        pa.field("ozone", pa.float64(), nullable=True),
        pa.field("temperature_c", pa.float64(), nullable=True),
        pa.field("relative_humidity_pct", pa.float64(), nullable=True),
        pa.field("wind_speed_kmh", pa.float64(), nullable=True),
        pa.field("precipitation_mm", pa.float64(), nullable=True),
        pa.field("is_forecast", pa.bool_(), nullable=False),
        pa.field("ingested_at_utc", pa.timestamp("us", tz="UTC"), nullable=False),
        pa.field("batch_id", pa.string(), nullable=False),
    ]
)

QUARANTINE_ICEBERG_SCHEMA = Schema(
    NestedField(1, "quarantine_id", StringType(), required=True),
    NestedField(2, "source", StringType(), required=True),
    NestedField(3, "zone_id", StringType(), required=True),
    NestedField(4, "city", StringType(), required=True),
    NestedField(5, "observed_date", DateType(), required=True),
    NestedField(6, "failure_reason", StringType(), required=True),
    NestedField(7, "error_details", StringType(), required=True),
    NestedField(8, "raw_payload_json", StringType(), required=True),
    NestedField(9, "quarantined_at_utc", TimestamptzType(), required=True),
    NestedField(10, "batch_id", StringType(), required=True),
)

QUARANTINE_ARROW_SCHEMA = pa.schema(
    [
        pa.field("quarantine_id", pa.string(), nullable=False),
        pa.field("source", pa.string(), nullable=False),
        pa.field("zone_id", pa.string(), nullable=False),
        pa.field("city", pa.string(), nullable=False),
        pa.field("observed_date", pa.date32(), nullable=False),
        pa.field("failure_reason", pa.string(), nullable=False),
        pa.field("error_details", pa.string(), nullable=False),
        pa.field("raw_payload_json", pa.string(), nullable=False),
        pa.field("quarantined_at_utc", pa.timestamp("us", tz="UTC"), nullable=False),
        pa.field("batch_id", pa.string(), nullable=False),
    ]
)


@dataclass
class WriteMetrics:
    bronze_written: int = 0
    silver_inserted: int = 0
    silver_deduped_skipped: int = 0
    quarantine_written: int = 0
    silver_snapshot_id: int | None = None
    quarantine_snapshot_id: int | None = None


class IcebergLakehouse:
    """Dual-mode Apache Iceberg lakehouse manager (Local SQLite/FS, MinIO S3, AWS S3+Glue)."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.catalog = self._init_catalog()
        self._ensure_tables()

    def _init_catalog(self) -> Catalog:
        mode = self.settings.storage_mode
        if mode == "local":
            warehouse_dir = self.settings.warehouse_path
            warehouse_dir.mkdir(parents=True, exist_ok=True)
            catalog_db = warehouse_dir / "iceberg_catalog.db"
            # file:// + as_posix() produces file://E:/... on Windows and file:///... on Linux,
            # matching PyArrowFileIO.parse_location's f"{uri.netloc}{uri.path}" across both OSes.
            warehouse_uri = f"file://{warehouse_dir.as_posix()}"
            return load_catalog(
                "aeropulse_local",
                **{
                    "type": "sql",
                    "uri": f"sqlite:///{catalog_db.as_posix()}",
                    "warehouse": warehouse_uri,
                },
            )

        if mode == "minio":
            warehouse_dir = self.settings.warehouse_path
            warehouse_dir.mkdir(parents=True, exist_ok=True)
            catalog_db = warehouse_dir / "iceberg_minio_catalog.db"
            return load_catalog(
                "aeropulse_minio",
                **{
                    "type": "sql",
                    "uri": f"sqlite:///{catalog_db.as_posix()}",
                    "warehouse": f"s3://{self.settings.s3_bucket}/warehouse",
                    "s3.endpoint": self.settings.s3_endpoint_url,
                    "s3.access-key-id": self.settings.aws_access_key_id,
                    "s3.secret-access-key": self.settings.aws_secret_access_key,
                    "s3.region": self.settings.s3_region,
                    "s3.path-style-access": "true",
                },
            )

        if mode == "aws":
            return load_catalog(
                "aeropulse_aws_glue",
                **{
                    "type": "glue",
                    "s3.region": self.settings.s3_region,
                    "warehouse": f"s3://{self.settings.s3_bucket}/warehouse",
                },
            )

        raise ValueError(f"Unsupported storage_mode: {mode}")

    def _ensure_tables(self) -> None:
        try:
            self.catalog.create_namespace(NAMESPACE)
        except NamespaceAlreadyExistsError:
            pass

        if not self.catalog.table_exists(BRONZE_TABLE):
            self.catalog.create_table(
                identifier=BRONZE_TABLE,
                schema=BRONZE_ICEBERG_SCHEMA,
                partition_spec=PartitionSpec(
                    PartitionField(5, 1000, IdentityTransform(), "observed_date"),
                    PartitionField(2, 1001, IdentityTransform(), "source"),
                ),
            )

        if not self.catalog.table_exists(SILVER_TABLE):
            self.catalog.create_table(
                identifier=SILVER_TABLE,
                schema=SILVER_ICEBERG_SCHEMA,
                partition_spec=PartitionSpec(
                    PartitionField(10, 1000, IdentityTransform(), "observed_date"),
                    PartitionField(6, 1001, IdentityTransform(), "country_code"),
                ),
            )

        if not self.catalog.table_exists(QUARANTINE_TABLE):
            self.catalog.create_table(
                identifier=QUARANTINE_TABLE,
                schema=QUARANTINE_ICEBERG_SCHEMA,
                partition_spec=PartitionSpec(
                    PartitionField(5, 1000, IdentityTransform(), "observed_date"),
                ),
            )

    @property
    def bronze_table(self) -> Table:
        return self.catalog.load_table(BRONZE_TABLE)

    @property
    def silver_table(self) -> Table:
        return self.catalog.load_table(SILVER_TABLE)

    @property
    def quarantine_table(self) -> Table:
        return self.catalog.load_table(QUARANTINE_TABLE)

    def append_bronze(self, records: list[BronzePayloadRecord]) -> int:
        if not records:
            return 0
        arrow_table = pa.Table.from_pylist(
            [r.model_dump() for r in records],
            schema=BRONZE_ARROW_SCHEMA,
        )
        self.bronze_table.append(arrow_table)
        return len(records)

    def append_silver_idempotent(
        self, records: list[TelemetryRecord]
    ) -> tuple[int, int, int | None]:
        """Append valid telemetry idempotently using deterministic `record_id` deduplication.

        Scans only the affected `observed_date` partitions in Iceberg (partition pruning!)
        to avoid duplicates on pipeline reruns or overlapping forecast windows.
        """
        if not records:
            tbl = self.silver_table
            snap = tbl.current_snapshot()
            return 0, 0, snap.snapshot_id if snap else None

        # Deduplicate within the incoming batch first
        deduped_batch: dict[str, TelemetryRecord] = {}
        for rec in records:
            deduped_batch[rec.record_id] = rec
        unique_incoming = list(deduped_batch.values())

        tbl = self.silver_table
        touched_dates = sorted({r.observed_date.isoformat() for r in unique_incoming})
        existing_ids: set[str] = set()

        if tbl.current_snapshot() is not None:
            scan = tbl.scan(
                row_filter=In("observed_date", touched_dates),
                selected_fields=("record_id",),
            )
            existing_arrow = scan.to_arrow()
            if existing_arrow.num_rows > 0:
                existing_ids = set(existing_arrow.column("record_id").to_pylist())

        new_records = [r for r in unique_incoming if r.record_id not in existing_ids]
        skipped_count = len(records) - len(new_records)

        if new_records:
            arrow_table = pa.Table.from_pylist(
                [r.model_dump() for r in new_records],
                schema=SILVER_ARROW_SCHEMA,
            )
            tbl.append(arrow_table)
            tbl.refresh()

        snap = tbl.current_snapshot()
        return len(new_records), skipped_count, snap.snapshot_id if snap else None

    def append_quarantine(self, records: list[QuarantineRecord]) -> tuple[int, int | None]:
        tbl = self.quarantine_table
        if not records:
            snap = tbl.current_snapshot()
            return 0, snap.snapshot_id if snap else None

        arrow_table = pa.Table.from_pylist(
            [r.model_dump() for r in records],
            schema=QUARANTINE_ARROW_SCHEMA,
        )
        tbl.append(arrow_table)
        tbl.refresh()
        snap = tbl.current_snapshot()
        return len(records), snap.snapshot_id if snap else None

    def query_latest_city_snapshot(self) -> list[dict[str, Any]]:
        """Query latest observed (non-forecast) reading per zone via DuckDB on Iceberg Arrow."""
        tbl = self.silver_table
        if tbl.current_snapshot() is None:
            return []

        arrow_tbl = tbl.scan().to_arrow()
        if arrow_tbl.num_rows == 0:
            return []

        con = duckdb.connect()
        con.register("silver_telemetry", arrow_tbl)
        rows = con.execute(
            """
            WITH ranked AS (
                SELECT
                    city,
                    district,
                    country_code,
                    observed_at_utc,
                    pm25,
                    pm10,
                    us_aqi,
                    temperature_c,
                    relative_humidity_pct,
                    ROW_NUMBER() OVER (
                        PARTITION BY zone_id
                        ORDER BY observed_at_utc DESC
                    ) AS rn
                FROM silver_telemetry
                WHERE is_forecast = FALSE
            )
            SELECT
                city,
                district,
                country_code,
                observed_at_utc,
                ROUND(pm25, 1) AS pm25,
                ROUND(pm10, 1) AS pm10,
                us_aqi,
                ROUND(temperature_c, 1) AS temp_c,
                ROUND(relative_humidity_pct, 0) AS humidity_pct
            FROM ranked
            WHERE rn = 1
            ORDER BY country_code DESC, city, district
            """
        ).fetchall()
        cols = [
            "city",
            "district",
            "country_code",
            "observed_at_utc",
            "pm25",
            "pm10",
            "us_aqi",
            "temp_c",
            "humidity_pct",
        ]
        return [dict(zip(cols, row, strict=True)) for row in rows]
