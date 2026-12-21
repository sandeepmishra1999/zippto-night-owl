with c as (select customer_id, count(*) n from sl where is_night group by 1)
select count(*) night_customers, sum((n>=2)::int) repeaters, round(100.0*avg((n>=2)::int),2) night_repeat_pct from c
