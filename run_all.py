"""Reproduce every answer. Usage: python run_all.py [DATA_DIR]   (default ./data)
DATA_DIR needs: orders.csv.gz (or orders.csv), stores.csv, experiment_assignment.csv,
cost_rider_by_hour.csv, cost_sheet.json  (the organisers' files, not committed)."""
import sys, os, json, glob, duckdb

DATA = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'data')
HERE = os.path.dirname(os.path.abspath(__file__))
cost = json.load(open(f'{DATA}/cost_sheet.json'))
P = dict(MARGIN=cost['gross_margin_on_goods'], PACK=cost['packaging_cost_per_order'],
         STORE_NIGHT=cost['night_store_cost_per_store_per_night_inr'])
orders = next(p for p in (f'{DATA}/orders.csv.gz', f'{DATA}/orders.csv') if os.path.exists(p))

con = duckdb.connect()
con.execute(f"create view raw as select * from read_csv('{orders}', all_varchar=true)")
con.execute(f"create view stores as select * from read_csv('{DATA}/stores.csv')")
con.execute(f"create view assign as select * from read_csv('{DATA}/experiment_assignment.csv')")
con.execute(f"create view rider_cost as select * from read_csv('{DATA}/cost_rider_by_hour.csv')")

def sql(name):
    s = open(f'{HERE}/sql/{name}.sql').read()
    for k, v in P.items():
        s = s.replace('{' + k + '}', str(v))
    return s

for stmt in sql('00_clean').split(';'):
    if stmt.strip():
        con.execute(stmt)

os.makedirs(f'{HERE}/outputs', exist_ok=True)
for f in sorted(glob.glob(f'{HERE}/sql/[qx]*.sql')):
    name = os.path.basename(f)[:-4]
    df = con.execute(sql(name)).df()
    df.to_csv(f'{HERE}/outputs/{name}.csv', index=False)
    print(f'--- {name}\n{df.to_string(index=False)}\n')
