select
    quarantine_id,
    source,
    zone_id,
    city,
    observed_date,
    failure_reason,
    error_details,
    raw_payload_json,
    quarantined_at_utc,
    batch_id
from {{ source('raw_iceberg', 'quarantine_telemetry_errors') }}
