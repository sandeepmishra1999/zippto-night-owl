select hr as hour_ist, count(*) orders, round(avg(net_revenue - rider_cost - packaging),2) cm_before_store,
       round(100.0*avg((delivered_minutes<=promised_minutes)::int),1) on_time_pct
from sl where is_night group by 1 order by 1
