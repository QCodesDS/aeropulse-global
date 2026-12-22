"""Configuration and monitored global/Vietnam urban telemetry zones."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


@dataclass(frozen=True)
class MonitoredZone:
    zone_id: str
    city: str
    district: str
    country_code: str
    latitude: float
    longitude: float
    timezone: str


# 10 monitored zones across 6 Global & Vietnam cities:
# - District-level granularity in Hanoi & HCMC for real local users (runners, parents)
# - Major international cities for Global Remote portfolio demos
MONITORED_ZONES: tuple[MonitoredZone, ...] = (
    # Vietnam — Hanoi (3 districts enable same-city spatial anomaly cross-checking)
    MonitoredZone(
        zone_id="vn-hanoi-cau-giay",
        city="Hanoi",
        district="Cau Giay",
        country_code="VN",
        latitude=21.0333,
        longitude=105.7944,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="vn-hanoi-hoan-kiem",
        city="Hanoi",
        district="Hoan Kiem",
        country_code="VN",
        latitude=21.0285,
        longitude=105.8542,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="vn-hanoi-tay-ho",
        city="Hanoi",
        district="Tay Ho",
        country_code="VN",
        latitude=21.0680,
        longitude=105.8235,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # Vietnam — Ho Chi Minh City (3 districts enable same-city spatial anomaly cross-checking)
    MonitoredZone(
        zone_id="vn-hcmc-district-1",
        city="Ho Chi Minh City",
        district="District 1",
        country_code="VN",
        latitude=10.7769,
        longitude=106.7009,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="vn-hcmc-thu-duc",
        city="Ho Chi Minh City",
        district="Thu Duc",
        country_code="VN",
        latitude=10.8494,
        longitude=106.7537,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="vn-hcmc-binh-thanh",
        city="Ho Chi Minh City",
        district="Binh Thanh",
        country_code="VN",
        latitude=10.8106,
        longitude=106.7091,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # Global benchmark cities
    MonitoredZone(
        zone_id="sg-singapore-central",
        city="Singapore",
        district="Marina Bay",
        country_code="SG",
        latitude=1.2834,
        longitude=103.8607,
        timezone="Asia/Singapore",
    ),
    MonitoredZone(
        zone_id="jp-tokyo-shibuya",
        city="Tokyo",
        district="Shibuya",
        country_code="JP",
        latitude=35.6595,
        longitude=139.7004,
        timezone="Asia/Tokyo",
    ),
    MonitoredZone(
        zone_id="gb-london-westminster",
        city="London",
        district="Westminster",
        country_code="GB",
        latitude=51.5007,
        longitude=-0.1246,
        timezone="Europe/London",
    ),
    MonitoredZone(
        zone_id="us-new-york-manhattan",
        city="New York",
        district="Manhattan",
        country_code="US",
        latitude=40.7580,
        longitude=-73.9855,
        timezone="America/New_York",
    ),
)

ZONE_BY_ID: dict[str, MonitoredZone] = {z.zone_id: z for z in MONITORED_ZONES}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    aeropulse_env: str = "dev"
    storage_mode: Literal["local", "minio", "aws"] = "local"
    local_warehouse_dir: str = "data/warehouse"

    s3_bucket: str = "aeropulse-lakehouse"
    s3_endpoint_url: str = "http://localhost:9000"
    s3_region: str = "ap-southeast-1"
    aws_access_key_id: str = "minioadmin"
    aws_secret_access_key: str = "minioadmin123"

    database_url: str = ""
    local_oltp_sqlite_path: str = "data/oltp/aeropulse_app.db"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "aeropulse"
    postgres_user: str = "aeropulse"
    postgres_password: str = "aeropulse_dev_pass"

    openaq_api_key: str = ""
    telegram_bot_token: str = ""
    dashboard_url: str = "https://qcodesds.github.io/aeropulse-global/"

    @property
    def warehouse_path(self) -> Path:
        return Path(self.local_warehouse_dir).resolve()

    @property
    def oltp_sqlite_path(self) -> Path:
        return Path(self.local_oltp_sqlite_path).resolve()


def get_settings() -> Settings:
    return Settings()
