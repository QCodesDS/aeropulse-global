-- Product Analytics Mart 1: Activation Funnel (bot_started -> language -> subscribe -> alert -> feedback)
with funnel_stages as (
    select 1 as step_order, 'bot_started' as stage_name
    union all select 2, 'language_selected'
    union all select 3, 'zone_subscribed'
    union all select 4, 'alert_sent'
    union all select 5, 'feedback_submitted'
),

stage_counts as (
    select
        fs.step_order,
        fs.stage_name,
        count(distinct e.user_id) as users_reached
    from funnel_stages fs
    left join {{ source('raw_oltp', 'user_events') }} e
        on e.event_type = fs.stage_name
    group by fs.step_order, fs.stage_name
),

with_rates as (
    select
        step_order,
        stage_name,
        users_reached,
        lag(users_reached) over (order by step_order) as prev_stage_users,
        first_value(users_reached) over (order by step_order) as top_of_funnel_users
    from stage_counts
)

select
    step_order,
    stage_name,
    users_reached,
    case
        when step_order = 1 then 100.0
        when coalesce(prev_stage_users, 0) = 0 then 0.0
        else round(least(100.0, 100.0 * users_reached / prev_stage_users), 2)
    end as step_conversion_pct,
    case
        when coalesce(top_of_funnel_users, 0) = 0 then 0.0
        else round(least(100.0, 100.0 * users_reached / top_of_funnel_users), 2)
    end as overall_conversion_pct
from with_rates
order by step_order
