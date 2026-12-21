select case when is_night then 'night' else 'day' end daypart, count(*) orders, round(avg(gmv),2) aov_gmv
from sl group by 1 order by 1 desc
