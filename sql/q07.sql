with c as (select city, count(*) n, sum(net_revenue - rider_cost - packaging) contrib_before_store from sl where is_night group by 1)
select c.city, n night_orders, night_stores, round(contrib_before_store,0) contrib_before_store, round(night_store_cost,0) night_store_cost,
       round((contrib_before_store - night_store_cost)/n,2) cm_per_night_order
from c join store_cost using(city) order by cm_per_night_order
