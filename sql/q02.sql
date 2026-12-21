select city, round(sum(gmv),2) gmv, round(sum(refund_gmv),2) refunds, round(sum(gmv)-sum(refund_gmv),2) net_gmv,
       rank() over (order by sum(gmv)-sum(refund_gmv) desc) as rnk
from sl group by city order by net_gmv desc
