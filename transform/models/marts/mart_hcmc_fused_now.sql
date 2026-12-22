-- Hero Multi-Source Geospatial Fusion Mart:
-- For each of HCMC's 22 districts, fuses live physical ground-sensor measurements (WAQI/OpenAQ)
-- within a 15 km Haversine radius, falling back gracefully to Open-Meteo CAMS for outer counties
-- or whenever ground-sensor APIs are offline/unconfigured.

with latest_model as (
    select
        *,
        row_number() over (
            partition by zone_id
            order by observed_at_utc desc
        ) as rn
    from {{ ref('fct_aqi_hourly') }}
    where is_forecast = false
),

district_now as (
    select
        m.zone_id,
        m.city,
        m.district,
        m.district_vi,
        m.country_code,
        m.region,
        z.latitude as district_lat,
        z.longitude as district_lon,
        m.observed_at_utc,
        m.observed_at_local,
        m.local_hour,
        m.pm25 as model_pm25,
        m.pm10,
        m.us_aqi as model_us_aqi,
        m.eu_aqi,
        m.no2,
        m.ozone,
        m.temperature_c,
        m.relative_humidity_pct,
        m.wind_speed_kmh,
        coalesce(m.precipitation_mm, 0.0) as precipitation_mm,
        m.pm25_rolling_24h_avg,
        m.pm25_delta_prev_hour
    from latest_model m
    inner join {{ ref('dim_zone') }} z on m.zone_id = z.zone_id
    where m.rn = 1
),

candidate_matches as (
    select
        d.zone_id,
        s.station_id,
        s.station_source,
        s.station_name,
        s.observed_at_utc as station_observed_at_utc,
        s.pm25 as station_pm25,
        s.us_aqi as station_us_aqi,
        6371.0 * 2.0 * asin(
            least(
                1.0,
                sqrt(
                    power(sin(radians(s.latitude - d.district_lat) / 2.0), 2)
                    + cos(radians(d.district_lat))
                    * cos(radians(s.latitude))
                    * power(sin(radians(s.longitude - d.district_lon) / 2.0), 2)
                )
            )
        ) as distance_km
    from district_now d
    inner join {{ ref('stg_ground_stations') }} s on true
),

nearest_station as (
    select
        *,
        row_number() over (
            partition by zone_id
            order by distance_km asc, station_observed_at_utc desc
        ) as dist_rank
    from candidate_matches
    where distance_km <= 15.0
),

fused_raw as (
    select
        d.zone_id,
        d.city,
        d.district,
        d.district_vi,
        d.country_code,
        d.region,
        coalesce(ns.station_observed_at_utc, d.observed_at_utc) as observed_at_utc,
        d.observed_at_local,
        d.local_hour,
        round(coalesce(ns.station_pm25, d.model_pm25), 1) as pm25,
        round(d.pm10, 1) as pm10,
        cast(coalesce(ns.station_us_aqi, d.model_us_aqi) as integer) as us_aqi,
        d.eu_aqi,
        round(d.no2, 1) as no2,
        round(d.ozone, 1) as ozone,
        round(d.temperature_c, 1) as temperature_c,
        round(d.relative_humidity_pct, 0) as relative_humidity_pct,
        round(d.wind_speed_kmh, 1) as wind_speed_kmh,
        round(d.precipitation_mm, 1) as precipitation_mm,
        d.pm25_rolling_24h_avg,
        d.pm25_delta_prev_hour,
        round(d.model_pm25, 1) as model_pm25,
        d.model_us_aqi,
        case
            when ns.station_id is not null then 'GROUND_SENSOR'
            else 'SATELLITE_MODEL'
        end as data_source_type,
        coalesce(ns.station_name, 'Open-Meteo CAMS') as source_station_name,
        round(ns.distance_km, 1) as source_distance_km
    from district_now d
    left join nearest_station ns
        on d.zone_id = ns.zone_id
       and ns.dist_rank = 1
)

select
    *,
    case
        when us_aqi is null then 'Unknown'
        when us_aqi <= 50 then 'Good'
        when us_aqi <= 100 then 'Moderate'
        when us_aqi <= 150 then 'Unhealthy for Sensitive Groups'
        when us_aqi <= 200 then 'Unhealthy'
        when us_aqi <= 300 then 'Very Unhealthy'
        else 'Hazardous'
    end as aqi_category,
    case
        when us_aqi is null then '#64748b'
        when us_aqi <= 50 then '#10b981'
        when us_aqi <= 100 then '#f59e0b'
        when us_aqi <= 150 then '#f97316'
        when us_aqi <= 200 then '#ef4444'
        when us_aqi <= 300 then '#a855f7'
        else '#881337'
    end as aqi_color_hex,
    cast(
        round(
            greatest(
                0.0,
                least(
                    100.0,
                    100.0
                    - coalesce(pm25, 0.0) * 1.15
                    - greatest(0.0, coalesce(us_aqi, 0) - 35.0) * 0.35
                    - coalesce(precipitation_mm, 0.0) * 18.0
                    - case
                        when temperature_c > 30.0 then (temperature_c - 30.0) * 3.0
                        when temperature_c < 8.0 then (8.0 - temperature_c) * 2.0
                        else 0.0
                      end
                    - greatest(0.0, coalesce(relative_humidity_pct, 50.0) - 85.0) * 0.6
                )
            )
        ) as integer
    ) as running_score
from fused_raw
