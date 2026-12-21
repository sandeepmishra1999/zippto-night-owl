"""CFO scenarios (8 launch weeks, 56 nights). A MODEL on measured outputs, not a measurement.
Run after run_all.py. Assumptions are stated in the output and in the report."""
import pandas as pd
o = 'outputs/'
be = pd.read_csv(o+'x_breakeven.csv').set_index('city')
ex = pd.read_csv(o+'x_experiment.csv').set_index('experiment_group')
fee = pd.read_csv(o+'x_night_fee.csv').set_index('experiment_group')
q6 = pd.read_csv(o+'q06.csv').set_index('daypart')
NIGHTS, COST = 56, 2300
ctrl_rate, blended = ex.loc['control','night_orders_per_user'], (ex.night_orders_per_user*ex.users).sum()/ex.users.sum()
vol = ctrl_rate/blended          # night volume if everyone pays the Rs25 fee (control behaviour)
cm_paid = fee.loc['control','cm_before_store_per_order']
rows = []
def add(name, orders, stores, note):
    contrib = orders*cm_paid if name != 'A. Status quo' else q6.loc['night','net_revenue']-q6.loc['night','rider_cost']-q6.loc['night','packaging']
    cost = stores*NIGHTS*COST
    rows.append(dict(scenario=name, night_orders=round(orders), stores=stores, contribution_before_store=round(contrib),
                     store_cost=cost, night_profit=round(contrib-cost), note=note))
add('A. Status quo', be.orders.sum(), 16, 'Measured: half the users get free delivery')
add('B. End free delivery', be.orders.sum()*vol, 16, 'Everyone pays Rs25; volume falls to control-group rate (-%.1f%%)' % (100*(1-vol)))
cut = {'Bengaluru':3,'Mumbai':3,'Gurugram':2,'Hyderabad':2}
add('C. B + right-size stores (3/3/2/2)', be.orders.sum()*vol, sum(cut.values()), 'Assumes demand moves to the remaining stores (no loss)')
add('C2. Same, but 20% of night demand lost', be.orders.sum()*vol*0.8, sum(cut.values()), 'Stress test of the consolidation assumption')
add('D. Switch night off', 0, 0, 'Stops the loss; forgoes the night customers')
df = pd.DataFrame(rows); df.to_csv(o+'scenarios.csv', index=False); print(df.to_string(index=False))
inc = ex.loc['free_delivery'].night_cm_per_user - ex.loc['control'].night_cm_per_user
print('free-delivery night CM change per assigned user', round(inc,2), 'x users', round(inc*ex.loc['free_delivery'].users))
