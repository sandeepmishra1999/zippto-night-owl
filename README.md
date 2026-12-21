# Zippto Night Owl: should night delivery continue?

India AI Open, Round 2, Data Analyst (Gen AI) · Build.

**What this is.** SQL (DuckDB) that cleans ~340k raw order rows and answers the 12 business questions, a Streamlit dashboard, and a CFO memo + report.
**Headline.** Night loses ₹6.3 lakh over 8 weeks (−₹21.52 per order vs +₹97.17 by day) because stores average ~33 orders a night against a ~47 break-even; free delivery lifts night orders +14.85% but loses money on each one.
**Recommendation.** End free delivery, cut night stores from 16 to 10, re-test at week 12.

## Layout
| Path | What |
|---|---|
| `sql/00_clean.sql` | Cleaning: UTC→IST, de-duplication, city mapping, test/cancelled removal, refund linking, cost joins |
| `sql/q01.sql` … `q12.sql` | One query per business question |
| `sql/x_*.sql` | Extra analysis for the dashboard and memo (weekly, hourly, break-even, experiment) |
| `run_all.py` | Runs cleaning + every query, writes `outputs/*.csv` |
| `scenarios.py`, `experiment_stats.py` | CFO scenarios (a model) and the significance test for the experiment |
| `app.py` | Streamlit dashboard (reads `outputs/`) |
| `report/` | `Zippto_Night_Owl_Report.pdf` (CFO memo + report) and the script that builds it |

## Run it
```bash
pip install -r requirements.txt
# put the organisers' files in ./data : orders.csv.gz, stores.csv, experiment_assignment.csv, cost_rider_by_hour.csv, cost_sheet.json
python run_all.py          # answers + outputs/*.csv
python scenarios.py        # outputs/scenarios.csv
python experiment_stats.py # lift significance
streamlit run app.py       # dashboard
```
The raw data is not committed. The dashboard only needs the small CSVs in `outputs/`, which are committed.

## Key cleaning decisions
- `legacy_pos` timestamps end in `Z` (UTC): +5:30 → IST. `app` timestamps are IST already.
- Each order appears once per system; the two copies match exactly after the shift. One row per `order_id` kept. 3,702 rows removed.
- Night = IST hour 0–3. Since launch = IST ≥ 2026-09-28. Refunds (`<id>-R`) follow the original order.
- Net revenue = 22% × (GMV − discount) + delivery fee. Night store cost = ₹2,300 × 16 stores × 56 nights, including empty store-nights.

Built with Claude as an AI assistant. All numbers were reproduced independently in pandas.
