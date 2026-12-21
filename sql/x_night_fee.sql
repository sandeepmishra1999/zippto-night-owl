select experiment_group, count(*) night_orders, round(avg(delivery_fee),2) avg_fee, round(avg(net_revenue - rider_cost - packaging),2) cm_before_store_per_order
from sl where is_night group by 1 order by 1
