-- Zippto Night Owl: cleaning. {DATA} is replaced by run_all.py with the data folder.
create or replace table typed as
select order_id, customer_id, store_id, rider_id,
  case lower(trim(city))
    when 'bengaluru' then 'Bengaluru' when 'bangalore' then 'Bengaluru' when 'blr' then 'Bengaluru'
    when 'mumbai' then 'Mumbai' when 'bombay' then 'Mumbai'
    when 'gurugram' then 'Gurugram' when 'gurgaon' then 'Gurugram'
    when 'hyderabad' then 'Hyderabad' when 'hyd' then 'Hyderabad' end as city,
  -- legacy_pos stamps end in Z = UTC -> add 5h30 to get IST, app stamps are already IST
  case when created_at like '%Z' then cast(replace(replace(created_at,'T',' '),'Z','') as timestamp) + interval 330 minute
       else cast(created_at as timestamp) end as ts_ist,
  source_system, status, cast(gmv as double) gmv, cast(discount as double) discount,
  cast(delivery_fee as double) delivery_fee, promo_code,
  cast(promised_minutes as int) promised_minutes, cast(delivered_minutes as double) delivered_minutes,
  is_test = 'True' as is_test,
  -- every order is logged once by app and once by legacy_pos: keep one row per order_id (app preferred)
  row_number() over (partition by order_id order by (source_system='app') desc) as rn
from raw;

create or replace table dedup as select * from typed where rn = 1;

-- cleaned delivered orders, all 16 weeks (test orders and refund rows excluded)
create or replace table orders as
select *, hour(ts_ist) as hr, hour(ts_ist) < 4 as is_night, cast(ts_ist as date) as d,
       ts_ist >= timestamp '2026-09-28 00:00:00' as since_launch
from dedup where status='DELIVERED' and not is_test and order_id not like '%-R';

-- refund rows ('<order_id>-R') linked back to the original order
create or replace table refunds as
select replace(order_id,'-R','') as order_id, -gmv as refund_gmv from dedup
where status='REFUNDED' and not is_test;

-- since-launch orders with refund, rider cost, net revenue and experiment group
create or replace table sl as
select o.*, coalesce(r.refund_gmv,0) as refund_gmv, rc.rider_cost_per_order as rider_cost,
       {MARGIN} * (o.gmv - o.discount) + o.delivery_fee as net_revenue,
       {PACK} as packaging, a.experiment_group
from orders o
left join refunds r using(order_id)
join rider_cost rc on rc.hour = o.hr
left join assign a using(customer_id)
where o.since_launch;

-- night store cost: every night-enabled store, every night since launch (also store-nights with 0 orders)
create or replace table store_cost as
select s.city, count(*) as night_stores,
       count(*) * (select count(distinct d) from orders where since_launch) * {STORE_NIGHT} as night_store_cost
from stores s where night_enabled group by 1;
