-- night carries the full store cost (incl. store-nights with no orders); day carries none
with agg as (select is_night, count(*) n, sum(net_revenue) rev, sum(rider_cost) rider, sum(packaging) pack from sl group by 1),
     sc as (select sum(night_store_cost) c from store_cost)
select case when is_night then 'night' else 'day' end daypart, n orders, round(rev,0) net_revenue, round(rider,0) rider_cost,
       round(pack,0) packaging, round(case when is_night then (select c from sc) else 0 end,0) night_store_cost,
       round((rev - rider - pack - case when is_night then (select c from sc) else 0 end)/n, 2) cm_per_order
from agg order by is_night desc
