with n as (select city, count(*) orders, avg(net_revenue - rider_cost - packaging) cm from sl where is_night group by 1),
     nights as (select count(distinct d) k from orders where since_launch)
select n.city, night_stores, orders, round(orders*1.0/(night_stores*(select k from nights)),1) orders_per_store_night,
       round(cm,2) cm_before_store_per_order, round({STORE_NIGHT}/cm,1) breakeven_orders_per_store_night
from n join store_cost using(city) order by 1
