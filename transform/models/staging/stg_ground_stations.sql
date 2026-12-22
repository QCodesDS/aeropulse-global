-- Active physical ground-sensor stations (WAQI / OpenAQ) observed within the last 12 hours
with raw_stations as (
    select
        zone_id as station_id,
        source as station_source,
        district as station_name,
        latitude,
        longitude,
        observed_at_utc,
        pm25,
        us_aqi,
        row_number() over (
            partition by zone_id
            order by observed_at_utc desc
        ) as rn
    from {{ source('raw_iceberg', 'silver_telemetry_clean') }}
    where source in ('waqi', 'openaq')
      and (us_aqi is not null or pm25 is not null)
      and observed_at_utc >= current_timestamp - interval 12 hour
)

select
    station_id,
    station_source,
    station_name,
    latitude,
    longitude,
    observed_at_utc,
    pm25,
    us_aqi
from raw_stations
where rn = 1
