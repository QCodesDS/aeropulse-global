-- Kimball Dimension Table: Monitored Global & Vietnam Zones (current SCD Type 2 version)
select
    zone_id,
    city,
    district,
    country_code,
    region,
    timezone,
    utc_offset_hours,
    latitude,
    longitude,
    quality_tier,
    sla_status,
    dbt_valid_from as scd_valid_from
from {{ ref('snap_dim_zone') }}
where dbt_valid_to is null
