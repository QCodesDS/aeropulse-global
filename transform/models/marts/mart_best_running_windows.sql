-- Hero Real-User Gold Mart: Top Outdoor Running & Family Activity Windows (Next 24h)
with upcoming_daytime as (
    select
        zone_id,
        city,
        district,
        country_code,
        observed_at_utc,
        observed_at_local,
        local_hour,
        pm25,
        us_aqi,
        aqi_category,
        aqi_color_hex,
        temperature_c,
        relative_humidity_pct,
        precipitation_mm,
        running_score,
        is_forecast
    from {{ ref('fct_aqi_hourly') }}
    where local_hour between 5 and 21
      and is_forecast = true
),

ranked_best as (
    select
        *,
        row_number() over (
            partition by zone_id
            order by running_score desc, coalesce(pm25, 999.0) asc, observed_at_utc asc
        ) as window_rank,
        row_number() over (
            partition by zone_id
            order by coalesce(pm25, -1.0) desc, running_score asc, observed_at_utc asc
        ) as worst_rank
    from upcoming_daytime
)

select
    zone_id,
    city,
    district,
    country_code,
    observed_at_utc,
    observed_at_local,
    local_hour,
    lpad(cast(local_hour as varchar), 2, '0') || ':00 - '
        || lpad(cast((local_hour + 1) % 24 as varchar), 2, '0') || ':00' as local_window_label,
    round(pm25, 1) as pm25,
    us_aqi,
    aqi_category,
    aqi_color_hex,
    round(temperature_c, 1) as temperature_c,
    round(relative_humidity_pct, 0) as relative_humidity_pct,
    round(coalesce(precipitation_mm, 0.0), 1) as precipitation_mm,
    running_score,
    case
        when window_rank <= 3 then 'RECOMMENDED'
        when worst_rank = 1 then 'AVOID_PEAK'
    end as window_type,
    case
        when window_rank <= 3 then window_rank
        else 99
    end as display_order
from ranked_best
where window_rank <= 3 or worst_rank = 1
order by zone_id, display_order
