-- Product Analytics Mart 3: Alert Delivery Volume, Feedback CTR & Precision by Alert Type
with deliveries as (
    select
        delivery_id,
        user_id,
        zone_id,
        alert_type,
        sent_at
    from {{ source('raw_oltp', 'alert_deliveries') }}
),

feedback as (
    select
        delivery_id,
        rating
    from {{ source('raw_oltp', 'user_feedback') }}
),

joined as (
    select
        d.alert_type,
        d.delivery_id,
        d.user_id,
        f.rating
    from deliveries d
    left join feedback f on d.delivery_id = f.delivery_id
)

select
    alert_type,
    count(distinct delivery_id) as total_deliveries,
    count(distinct user_id) as unique_users_reached,
    count(rating) as feedback_responses,
    case
        when count(distinct delivery_id) = 0 then 0.0
        else round(100.0 * count(rating) / count(distinct delivery_id), 1)
    end as feedback_ctr_pct,
    sum(case when rating = 'helpful' then 1 else 0 end) as helpful_count,
    sum(case when rating = 'inaccurate' then 1 else 0 end) as inaccurate_count,
    sum(case when rating = 'too_late' then 1 else 0 end) as too_late_count,
    case
        when count(rating) = 0 then 100.0
        else round(100.0 * sum(case when rating = 'helpful' then 1 else 0 end) / count(rating), 1)
    end as alert_precision_pct
from joined
group by alert_type
order by alert_type
