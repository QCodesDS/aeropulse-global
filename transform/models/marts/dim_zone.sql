-- Kimball Dimension Table: All 22 HCMC Districts (current SCD Type 2 version)
select
    zone_id,
    city,
    district,
    district_vi,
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
