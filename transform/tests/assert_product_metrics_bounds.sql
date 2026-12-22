-- Singular dbt test: verify Product Analytics conversion & retention percentages remain in [0, 100]
select
    'funnel' as source_mart,
    stage_name as item_key,
    overall_conversion_pct as pct_value
from {{ ref('mart_product_funnel') }}
where overall_conversion_pct < 0 or overall_conversion_pct > 100
   or step_conversion_pct < 0 or step_conversion_pct > 100

union all

select
    'cohort' as source_mart,
    cast(cohort_date as varchar) as item_key,
    day_1_retention_pct as pct_value
from {{ ref('mart_user_retention_cohort') }}
where day_1_retention_pct < 0 or day_1_retention_pct > 100
   or day_3_retention_pct < 0 or day_3_retention_pct > 100
   or day_7_retention_pct < 0 or day_7_retention_pct > 100
