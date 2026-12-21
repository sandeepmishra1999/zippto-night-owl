-- per assigned user (zero-order users included); store cost excluded so groups compare like for like
with u as (select customer_id, experiment_group g from assign),
 x as (select customer_id, sum(is_night::int) night_orders, sum((not is_night)::int) day_orders,
        sum(case when is_night then net_revenue - rider_cost - packaging else 0 end) night_cm,
        sum(net_revenue - rider_cost - packaging) total_cm from sl group by 1)
select g experiment_group, count(*) users, round(avg(coalesce(night_orders,0)),4) night_orders_per_user,
       round(avg(coalesce(day_orders,0)),4) day_orders_per_user, round(avg(coalesce(night_cm,0)),2) night_cm_per_user,
       round(avg(coalesce(total_cm,0)),2) total_cm_per_user, round(sum(coalesce(night_cm,0)),0) night_cm_total
from u left join x using(customer_id) group by 1 order by 1
