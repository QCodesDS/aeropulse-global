with zones as (
    select *
    from {{ source('raw_iceberg', 'zone_registry') }}
),

silver_stats as (
    select
        zone_id,
        count(*) as clean_records,
        max(case when is_forecast = false then observed_at_utc end) as latest_observed_utc,
        max(ingested_at_utc) as latest_ingested_utc
    from {{ ref('stg_telemetry_clean') }}
    group by 1
),

quarantine_stats as (
    select
        zone_id,
        count(*) as quarantined_records
    from {{ ref('stg_quarantine_errors') }}
    group by 1
),

top_reasons as (
    select
        zone_id,
        failure_reason as top_failure_reason,
        row_number() over (partition by zone_id order by count(*) desc, failure_reason asc) as rn
    from {{ ref('stg_quarantine_errors') }}
    group by zone_id, failure_reason
),

combined as (
    select
        z.zone_id,
        z.city,
        z.district,
        z.district_vi,
        z.country_code,
        z.region,
        z.timezone,
        z.utc_offset_hours,
        z.latitude,
        z.longitude,
        coalesce(s.clean_records, 0) as clean_records,
        coalesce(q.quarantined_records, 0) as quarantined_records,
        coalesce(s.clean_records, 0) + coalesce(q.quarantined_records, 0) as total_records,
        case
            when coalesce(s.clean_records, 0) + coalesce(q.quarantined_records, 0) = 0 then 100.0
            else round(
                100.0 * coalesce(s.clean_records, 0)
                / (coalesce(s.clean_records, 0) + coalesce(q.quarantined_records, 0)),
                2
            )
        end as quality_pass_rate_pct,
        s.latest_observed_utc,
        s.latest_ingested_utc,
        case
            when s.latest_observed_utc is null then null
            else cast(
                round(
                    greatest(
                        0.0,
                        epoch(current_timestamp - s.latest_observed_utc) / 60.0
                    )
                ) as integer
            )
        end as freshness_lag_minutes,
        coalesce(tr.top_failure_reason, 'none') as top_failure_reason
    from zones z
    left join silver_stats s on z.zone_id = s.zone_id
    left join quarantine_stats q on z.zone_id = q.zone_id
    left join top_reasons tr on z.zone_id = tr.zone_id and tr.rn = 1
)

select
    *,
    case
        when quality_pass_rate_pct >= 98.0 then 'EXCELLENT'
        when quality_pass_rate_pct >= 90.0 then 'GOOD'
        else 'DEGRADED'
    end as quality_tier,
    case
        when latest_observed_utc is null then 'NO_DATA'
        when freshness_lag_minutes <= 180 then 'HEALTHY'
        else 'STALE'
    end as sla_status
from combined
