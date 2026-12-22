with silver as (
    select *
    from {{ source('raw_iceberg', 'silver_telemetry_clean') }}
    where source = 'open_meteo'
),

zones as (
    select
        zone_id,
        district_vi,
        region,
        timezone,
        utc_offset_hours
    from {{ source('raw_iceberg', 'zone_registry') }}
),

enriched as (
    select
        s.record_id,
        s.source,
        s.zone_id,
        s.city,
        s.district,
        coalesce(z.district_vi, s.district) as district_vi,
        s.country_code,
        coalesce(z.region, 'Central') as region,
        coalesce(z.timezone, 'UTC') as timezone,
        coalesce(z.utc_offset_hours, 0) as utc_offset_hours,
        s.latitude,
        s.longitude,
        s.observed_at_utc,
        (s.observed_at_utc::timestamp + (coalesce(z.utc_offset_hours, 0) * interval 1 hour)) as observed_at_local,
        s.observed_date,
        extract(
            hour from (s.observed_at_utc::timestamp + (coalesce(z.utc_offset_hours, 0) * interval 1 hour))
        )::integer as local_hour,
        s.pm25,
        s.pm10,
        s.us_aqi,
        s.eu_aqi,
        s.no2,
        s.ozone,
        s.temperature_c,
        s.relative_humidity_pct,
        s.wind_speed_kmh,
        s.precipitation_mm,
        s.is_forecast,
        s.ingested_at_utc,
        s.batch_id,

        -- US EPA Air Quality Health Category
        case
            when s.us_aqi is null then 'Unknown'
            when s.us_aqi <= 50 then 'Good'
            when s.us_aqi <= 100 then 'Moderate'
            when s.us_aqi <= 150 then 'Unhealthy for Sensitive Groups'
            when s.us_aqi <= 200 then 'Unhealthy'
            when s.us_aqi <= 300 then 'Very Unhealthy'
            else 'Hazardous'
        end as aqi_category,

        case
            when s.us_aqi is null then '#64748b'
            when s.us_aqi <= 50 then '#10b981'
            when s.us_aqi <= 100 then '#f59e0b'
            when s.us_aqi <= 150 then '#f97316'
            when s.us_aqi <= 200 then '#ef4444'
            when s.us_aqi <= 300 then '#a855f7'
            else '#881337'
        end as aqi_color_hex,

        -- Outdoor Running & Exercise Suitability Score (0-100)
        cast(
            round(
                greatest(
                    0.0,
                    least(
                        100.0,
                        100.0
                        - coalesce(s.pm25, 0.0) * 1.15
                        - greatest(0.0, coalesce(s.us_aqi, 0) - 35.0) * 0.35
                        - coalesce(s.precipitation_mm, 0.0) * 18.0
                        - case
                            when s.temperature_c > 30.0 then (s.temperature_c - 30.0) * 3.0
                            when s.temperature_c < 8.0 then (8.0 - s.temperature_c) * 2.0
                            else 0.0
                          end
                        - greatest(0.0, coalesce(s.relative_humidity_pct, 50.0) - 85.0) * 0.6
                    )
                )
            ) as integer
        ) as running_score
    from silver s
    left join zones z on s.zone_id = z.zone_id
)

select * from enriched
