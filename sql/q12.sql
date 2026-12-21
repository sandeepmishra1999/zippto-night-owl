-- night orders per ASSIGNED user (users with zero night orders count in the denominator)
with u as (select customer_id, experiment_group from assign),
     n as (select customer_id, count(*) k from sl where is_night group by 1),
     g as (select experiment_group, count(*) assigned_users, coalesce(sum(k),0) night_orders,
                  coalesce(sum(k),0)*1.0/count(*) rate
           from u left join n using(customer_id) group by 1)
select experiment_group, assigned_users, night_orders, round(rate,4) night_orders_per_user,
       -- control sorts first, so first_value() is the control rate
       round(100*(rate / first_value(rate) over (order by experiment_group) - 1), 2) lift_vs_control_pct
from g order by 1
