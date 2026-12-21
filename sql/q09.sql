select case when is_night then 'night' else 'day' end daypart, round(sum(gmv),2) gmv, round(sum(refund_gmv),2) refunded_gmv,
       round(100.0*sum(refund_gmv)/sum(gmv),2) refund_rate_pct
from sl group by 1 order by 1 desc
