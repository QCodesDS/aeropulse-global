"""Configuration and all 22 administrative districts of Ho Chi Minh City."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

SubRegion = Literal["Central", "East", "South", "West", "North", "Suburban"]


@dataclass(frozen=True)
class MonitoredZone:
    zone_id: str
    city: str
    district: str
    district_vi: str
    sub_region: SubRegion
    country_code: str
    latitude: float
    longitude: float
    timezone: str


# Complete coverage of all 22 administrative units of Ho Chi Minh City:
# 16 Urban Districts + 1 Municipal City (Thu Duc) + 5 Rural Counties
MONITORED_ZONES: tuple[MonitoredZone, ...] = (
    # Central (7 districts)
    MonitoredZone(
        zone_id="hcmc-district-1",
        city="Ho Chi Minh City",
        district="District 1",
        district_vi="Quận 1",
        sub_region="Central",
        country_code="VN",
        latitude=10.7756,
        longitude=106.7018,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-3",
        city="Ho Chi Minh City",
        district="District 3",
        district_vi="Quận 3",
        sub_region="Central",
        country_code="VN",
        latitude=10.7824,
        longitude=106.6873,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-4",
        city="Ho Chi Minh City",
        district="District 4",
        district_vi="Quận 4",
        sub_region="Central",
        country_code="VN",
        latitude=10.7599,
        longitude=106.7062,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-5",
        city="Ho Chi Minh City",
        district="District 5",
        district_vi="Quận 5",
        sub_region="Central",
        country_code="VN",
        latitude=10.7549,
        longitude=106.6721,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-10",
        city="Ho Chi Minh City",
        district="District 10",
        district_vi="Quận 10",
        sub_region="Central",
        country_code="VN",
        latitude=10.7740,
        longitude=106.6672,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-binh-thanh",
        city="Ho Chi Minh City",
        district="Binh Thanh",
        district_vi="Bình Thạnh",
        sub_region="Central",
        country_code="VN",
        latitude=10.8081,
        longitude=106.7068,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-phu-nhuan",
        city="Ho Chi Minh City",
        district="Phu Nhuan",
        district_vi="Phú Nhuận",
        sub_region="Central",
        country_code="VN",
        latitude=10.8014,
        longitude=106.6778,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # East (1 municipal city)
    MonitoredZone(
        zone_id="hcmc-thu-duc",
        city="Ho Chi Minh City",
        district="Thu Duc City",
        district_vi="TP. Thủ Đức",
        sub_region="East",
        country_code="VN",
        latitude=10.8265,
        longitude=106.8112,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # South (3 districts/counties)
    MonitoredZone(
        zone_id="hcmc-district-7",
        city="Ho Chi Minh City",
        district="District 7",
        district_vi="Quận 7",
        sub_region="South",
        country_code="VN",
        latitude=10.7383,
        longitude=106.7283,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-nha-be",
        city="Ho Chi Minh City",
        district="Nha Be",
        district_vi="Huyện Nhà Bè",
        sub_region="South",
        country_code="VN",
        latitude=10.6797,
        longitude=106.7085,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-can-gio",
        city="Ho Chi Minh City",
        district="Can Gio",
        district_vi="Huyện Cần Giờ",
        sub_region="South",
        country_code="VN",
        latitude=10.5033,
        longitude=106.8675,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # West (5 districts)
    MonitoredZone(
        zone_id="hcmc-district-6",
        city="Ho Chi Minh City",
        district="District 6",
        district_vi="Quận 6",
        sub_region="West",
        country_code="VN",
        latitude=10.7453,
        longitude=106.6335,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-8",
        city="Ho Chi Minh City",
        district="District 8",
        district_vi="Quận 8",
        sub_region="West",
        country_code="VN",
        latitude=10.7207,
        longitude=106.6289,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-11",
        city="Ho Chi Minh City",
        district="District 11",
        district_vi="Quận 11",
        sub_region="West",
        country_code="VN",
        latitude=10.7632,
        longitude=106.6451,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-tan-phu",
        city="Ho Chi Minh City",
        district="Tan Phu",
        district_vi="Tân Phú",
        sub_region="West",
        country_code="VN",
        latitude=10.8068,
        longitude=106.6218,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-binh-tan",
        city="Ho Chi Minh City",
        district="Binh Tan",
        district_vi="Bình Tân",
        sub_region="West",
        country_code="VN",
        latitude=10.7531,
        longitude=106.5984,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # North (3 districts)
    MonitoredZone(
        zone_id="hcmc-tan-binh",
        city="Ho Chi Minh City",
        district="Tan Binh",
        district_vi="Tân Bình",
        sub_region="North",
        country_code="VN",
        latitude=10.8130,
        longitude=106.6524,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-go-vap",
        city="Ho Chi Minh City",
        district="Go Vap",
        district_vi="Gò Vấp",
        sub_region="North",
        country_code="VN",
        latitude=10.8405,
        longitude=106.6711,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-district-12",
        city="Ho Chi Minh City",
        district="District 12",
        district_vi="Quận 12",
        sub_region="North",
        country_code="VN",
        latitude=10.8753,
        longitude=106.6634,
        timezone="Asia/Ho_Chi_Minh",
    ),
    # Suburban / Outer Ring (3 counties)
    MonitoredZone(
        zone_id="hcmc-binh-chanh",
        city="Ho Chi Minh City",
        district="Binh Chanh",
        district_vi="Huyện Bình Chánh",
        sub_region="Suburban",
        country_code="VN",
        latitude=10.7970,
        longitude=106.5454,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-hoc-mon",
        city="Ho Chi Minh City",
        district="Hoc Mon",
        district_vi="Huyện Hóc Môn",
        sub_region="Suburban",
        country_code="VN",
        latitude=10.8810,
        longitude=106.5780,
        timezone="Asia/Ho_Chi_Minh",
    ),
    MonitoredZone(
        zone_id="hcmc-cu-chi",
        city="Ho Chi Minh City",
        district="Cu Chi",
        district_vi="Huyện Củ Chi",
        sub_region="Suburban",
        country_code="VN",
        latitude=11.0048,
        longitude=106.4873,
        timezone="Asia/Ho_Chi_Minh",
    ),
)

SUB_REGIONS: tuple[SubRegion, ...] = ("Central", "East", "South", "West", "North", "Suburban")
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
    waqi_api_token: str = ""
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
