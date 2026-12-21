select count(*) orders, sum(is_night::int) night_orders, round(100.0*sum(is_night::int)/count(*),2) night_share_pct from sl
