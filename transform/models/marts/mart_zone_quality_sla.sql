-- Data Observability & Quality SLA Mart (Silver + Quarantine Governance)
with zone_status as (
    select *
    from {{ ref('stg_zone_status') }}
),

snap_meta as (
    select
        max(case when table_name = 'aeropulse.silver_telemetry_clean' then snapshot_id end) as silver_snapshot_id,
        max(case when table_name = 'aeropulse.quarantine_telemetry_errors' then snapshot_id end) as quarantine_snapshot_id,
        max(exported_at_utc) as lakehouse_synced_at_utc
    from {{ source('raw_iceberg', 'iceberg_snapshot_metadata') }}
)

select
    z.zone_id,
    z.city,
    z.district,
    z.district_vi,
    z.country_code,
    z.region,
    z.total_records,
    z.clean_records,
    z.quarantined_records,
    z.quality_pass_rate_pct,
    z.quality_tier,
    z.latest_observed_utc,
    z.latest_ingested_utc,
    z.freshness_lag_minutes,
    z.sla_status,
    z.top_failure_reason,
    m.silver_snapshot_id,
    m.quarantine_snapshot_id,
    m.lakehouse_synced_at_utc
from zone_status z
cross join snap_meta m
order by z.country_code desc, z.city, z.district
