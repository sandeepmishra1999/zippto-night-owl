"""Is the free-delivery lift real? Welch t-test + bootstrap CI on night orders per assigned user.
Run after run_all.py (needs the duckdb tables, so it rebuilds them quickly)."""
import runpy, sys, numpy as np
sys.argv = ['run_all.py']
g = runpy.run_path('run_all.py')            # rebuilds tables, prints answers
con = g['con']
df = con.execute("""select a.experiment_group g, coalesce(n.k,0) k from assign a
  left join (select customer_id, count(*) k from sl where is_night group by 1) n using(customer_id)""").df()
from scipy import stats
f, c = df[df.g=='free_delivery'].k.values, df[df.g=='control'].k.values
t = stats.ttest_ind(f, c, equal_var=False)
rng = np.random.default_rng(7)
lifts = [rng.choice(f, len(f)).mean()/rng.choice(c, len(c)).mean()-1 for _ in range(2000)]
print('\nEXPERIMENT STATS')
print(f'night orders/user  free={f.mean():.4f}  control={c.mean():.4f}  lift={100*(f.mean()/c.mean()-1):.2f}%')
print(f'Welch t={t.statistic:.2f}  p={t.pvalue:.2e}')
print('95%% bootstrap CI for lift: %.1f%% to %.1f%%' % tuple(100*np.percentile(lifts,[2.5,97.5])))
