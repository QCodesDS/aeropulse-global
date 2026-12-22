{% snapshot snap_dim_zone %}

{{
    config(
        unique_key='zone_id',
        strategy='check',
        check_cols=['city', 'district', 'latitude', 'longitude', 'quality_tier', 'sla_status']
    )
}}

-- SCD Type 2 Snapshot: tracks historical changes to zone metadata, quality tier, and SLA status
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
    sla_status
from {{ ref('stg_zone_status') }}

{% endsnapshot %}
