-- Singular dbt Data Quality Test:
-- Fails if any running_score falls outside [0, 100] or if any clean PM2.5 value is negative.
select
    record_id,
    zone_id,
    pm25,
    running_score
from {{ ref('fct_aqi_hourly') }}
where running_score < 0
   or running_score > 100
   or (pm25 is not null and pm25 < 0)
