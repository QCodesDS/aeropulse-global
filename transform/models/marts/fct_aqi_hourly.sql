-- Kimball Core Fact Table: Hourly Urban Air Quality, Weather & Rolling Window Analytics
with base as (
    select *
    from {{ ref('stg_telemetry_clean') }}
)

select
    record_id,
    zone_id,
    source,
    city,
    district,
    district_vi,
    country_code,
    region,
    observed_at_utc,
    observed_at_local,
    observed_date,
    local_hour,
    is_forecast,
    pm25,
    pm10,
    us_aqi,
    eu_aqi,
    no2,
    ozone,
    temperature_c,
    relative_humidity_pct,
    wind_speed_kmh,
    precipitation_mm,
    aqi_category,
    aqi_color_hex,
    running_score,
    round(
        avg(pm25) over (
            partition by zone_id
            order by observed_at_utc
            rows between 23 preceding and current row
        ),
        2
    ) as pm25_rolling_24h_avg,
    round(
        pm25 - lag(pm25) over (
            partition by zone_id
            order by observed_at_utc
        ),
        2
    ) as pm25_delta_prev_hour,
    ingested_at_utc,
    batch_id
from base
