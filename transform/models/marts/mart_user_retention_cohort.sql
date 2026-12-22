-- Product Analytics Mart 2: Daily Signup Cohort Retention (D1 / D3 / D7)
with user_cohorts as (
    select
        user_id,
        cast(created_at as date) as cohort_date
    from {{ source('raw_oltp', 'users') }}
),

user_activity as (
    select distinct
        e.user_id,
        uc.cohort_date,
        datediff('day', uc.cohort_date, cast(e.created_at as date)) as day_offset
    from {{ source('raw_oltp', 'user_events') }} e
    inner join user_cohorts uc on e.user_id = uc.user_id
),

cohort_agg as (
    select
        uc.cohort_date,
        count(distinct uc.user_id) as cohort_size,
        count(distinct case when ua.day_offset >= 1 then ua.user_id end) as day_1_retained_users,
        count(distinct case when ua.day_offset >= 3 then ua.user_id end) as day_3_retained_users,
        count(distinct case when ua.day_offset >= 7 then ua.user_id end) as day_7_retained_users
    from user_cohorts uc
    left join user_activity ua on uc.user_id = ua.user_id
    group by uc.cohort_date
)

select
    cohort_date,
    cohort_size,
    day_1_retained_users,
    case
        when cohort_size = 0 then 0.0
        else round(100.0 * day_1_retained_users / cohort_size, 1)
    end as day_1_retention_pct,
    day_3_retained_users,
    case
        when cohort_size = 0 then 0.0
        else round(100.0 * day_3_retained_users / cohort_size, 1)
    end as day_3_retention_pct,
    day_7_retained_users,
    case
        when cohort_size = 0 then 0.0
        else round(100.0 * day_7_retained_users / cohort_size, 1)
    end as day_7_retention_pct
from cohort_agg
order by cohort_date desc
