select date_trunc('week', ts_ist)::date as week, count(*) filter (where not is_night) day_orders, count(*) filter (where is_night) night_orders
from orders group by 1 order by 1
