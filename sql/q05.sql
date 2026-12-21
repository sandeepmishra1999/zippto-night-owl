select case when is_night then 'night' else 'day' end daypart, count(*) orders,
       round(100.0*avg((delivered_minutes <= promised_minutes)::int),2) on_time_pct
from sl group by 1 order by 1 desc
