"""Builds report/Zippto_Night_Owl_Report.pdf from ../outputs. Run after run_all.py and scenarios.py."""
import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

O = '../outputs/'
rd = lambda n: pd.read_csv(O + n + '.csv')
q = {k: rd(k) for k in ['q01','q02','q03','q04','q05','q06','q07','q08','q09','q10','q11','q12']}
sc, be, ex, fee, wk = rd('scenarios'), rd('x_breakeven'), rd('x_experiment'), rd('x_night_fee'), rd('x_weekly')
BLUE, ORANGE, RED, GREY, INK = '#257de0', '#f47230', '#ec4647', '#666666', '#191919'
inr = lambda v: ('−' if v < 0 else '') + '₹' + f'{abs(v):,.0f}'
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'text.color': INK, 'axes.labelcolor': GREY})

# chart 1: orders per store-night vs break-even (direct labels)
d = be.sort_values('orders_per_store_night')
fig, ax = plt.subplots(figsize=(6.6, 2.9)); y = range(len(d))
ax.barh([i+0.2 for i in y], d.orders_per_store_night, 0.38, color=ORANGE, label='Actual orders per store per night')
ax.barh([i-0.2 for i in y], d.breakeven_orders_per_store_night, 0.38, color='#b8b8b8', label='Break-even (₹2,300 ÷ ₹49 per order)')
for i, (a, b) in enumerate(zip(d.orders_per_store_night, d.breakeven_orders_per_store_night)):
    ax.text(a+0.5, i+0.2, f'{a:.0f}', va='center'); ax.text(b+0.5, i-0.2, f'{b:.0f}', va='center', color=GREY)
ax.set_yticks(list(y)); ax.set_yticklabels(d.city); ax.set_xlim(0, 56); ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(0.45,-0.12), ncol=2, fontsize=8)
ax.set_title('Only Bengaluru is near break-even per store-night', loc='left', fontsize=10)
plt.tight_layout(); plt.savefig('c1.png', dpi=200); plt.close()

# chart 2: scenarios
s = sc[~sc.scenario.str.startswith('D')]
fig, ax = plt.subplots(figsize=(6.6, 2.6))
cols = [RED if v < 0 else BLUE for v in s.night_profit]
ax.barh(range(len(s)), s.night_profit/1e5, color=cols); ax.invert_yaxis(); ax.axvline(0, color=GREY, lw=0.8)
ax.set_yticks(range(len(s))); ax.set_yticklabels([x.replace('. ', '. ').replace(' (3/3/2/2)', '') for x in s.scenario])
for i, v in enumerate(s.night_profit):
    ax.text(v/1e5 + (0.15 if v >= 0 else -0.15), i, f'{v/1e5:+.1f} lakh', va='center', ha='left' if v >= 0 else 'right')
ax.set_xlim(-9.5, 6.5); ax.set_xlabel('Night profit after store cost, 8 weeks (₹ lakh)')
ax.set_title('Ending free delivery and right-sizing stores turns night profitable', loc='left', fontsize=10)
plt.tight_layout(); plt.savefig('c2.png', dpi=200); plt.close()

# ---- numbers used in text
n6 = q['q06'].set_index('daypart'); e = ex.set_index('experiment_group'); f = fee.set_index('experiment_group')
loss = sc.set_index('scenario').night_profit
lift = q['q12'].lift_vs_control_pct[1]
exp_delta = (e.night_cm_per_user.free_delivery - e.night_cm_per_user.control) * e.users.free_delivery
extra_orders = (e.night_orders_per_user.free_delivery - e.night_orders_per_user.control) * e.users.free_delivery

ss = getSampleStyleSheet()
H1 = ParagraphStyle('H1', parent=ss['Heading1'], fontSize=16, spaceAfter=4, textColor=INK)
H2 = ParagraphStyle('H2', parent=ss['Heading2'], fontSize=11.5, spaceBefore=8, spaceAfter=3, textColor=INK)
B = ParagraphStyle('B', parent=ss['BodyText'], fontSize=9.2, leading=12.6, spaceAfter=4)
SM = ParagraphStyle('SM', parent=B, fontSize=8, leading=10.5, textColor=GREY)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import glob
ttf = next(iter(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)), None)
ttfb = next(iter(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True)), None)
if ttf:
    pdfmetrics.registerFont(TTFont('DV', ttf)); pdfmetrics.registerFont(TTFont('DVB', ttfb or ttf))
    pdfmetrics.registerFontFamily('DV', normal='DV', bold='DVB', italic='DV', boldItalic='DVB')
    for st in (H1, H2, B, SM): st.fontName = 'DVB' if st in (H1, H2) else 'DV'
def P(t, st=B): return Paragraph(t, st)
def tbl(data, widths, head=True):
    t = Table([[Paragraph(str(c), SM if i else ParagraphStyle('h', parent=SM, textColor=INK, fontName='DVB' if ttf else 'Helvetica-Bold')) for c in r] for i, r in enumerate(data)], colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([('LINEBELOW', (0,0), (-1,0), 0.6, GREY), ('LINEBELOW', (0,1), (-1,-1), 0.25, '#dddddd'), ('VALIGN', (0,0), (-1,-1), 'TOP'),
                           ('TOPPADDING', (0,0), (-1,-1), 2.5), ('BOTTOMPADDING', (0,0), (-1,-1), 2.5)])); return t

doc = SimpleDocTemplate('Zippto_Night_Owl_Report.pdf', pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=1.6*cm, bottomMargin=1.6*cm,
                        title='Zippto Night Owl: CFO memo and analysis report', author='Data Analyst (Gen AI) · Round 2')
S = []
# ---------------- CFO MEMO
S += [P('CFO memo: Night Owl night delivery', H1),
      P('To: CFO, Zippto · Scope: 28 Sep – 22 Nov 2026 (56 nights, 4 cities, 16 night-enabled stores) · Basis: cleaned, delivered orders', SM),
      P('<b>Recommendation.</b> Do not scale night delivery or free night delivery as run today. Stop the free-delivery offer now, cut night stores from 16 to 10 (Bengaluru 3, Mumbai 3, Gurugram 2, Hyderabad 2), and review at week 12 with a stop-loss. If a city is still below break-even after that, switch night off there.', B),
      P('Why', H2),
      P(f'<b>1. Night loses money.</b> A night order earns about ₹49 after rider (₹58 per order vs ₹34–42 by day) and packaging, but the 16 stores cost ₹20.6 lakh to keep open for 56 nights. Result: <b>{n6.loc["night","cm_per_order"]:+.2f} per night order</b> against <b>{n6.loc["day","cm_per_order"]:+.2f} per day order</b>, a loss of <b>{inr(loss["A. Status quo"])}</b> over eight weeks. Night GMV is 14% of the total and 17% of orders.'),
      P(f'<b>2. The problem is store utilisation, not demand quality.</b> Break-even is about 47 orders per store per night. Bengaluru reaches 45 and Mumbai 40; Gurugram and Hyderabad reach about 23, half of break-even. Night customers are loyal ({q["q08"].night_repeat_pct[0]}% order again) and delivery is faster than by day ({q["q05"].set_index("daypart").on_time_pct["night"]}% on time vs {q["q05"].set_index("daypart").on_time_pct["day"]}%), so the product works; the footprint is too big.'),
      P(f'<b>3. Free delivery buys orders at a loss.</b> In the experiment (21,098 free vs 20,902 control users), free delivery lifted night orders per user from {e.night_orders_per_user.control} to {e.night_orders_per_user.free_delivery} (<b>+{lift}%</b>, p&lt;0.001, 95% interval about +10% to +20%). But it gives up the ₹25 fee on every order: contribution per night order fell from ₹{f.cm_before_store_per_order.control:.2f} to ₹{f.cm_before_store_per_order.free_delivery:.2f}. About {extra_orders:,.0f} extra orders did not cover the lost fees, so night contribution was <b>{inr(exp_delta)}</b> lower. Day orders did not change, so no cannibalisation is visible.'),
      Image('c2.png', width=15.5*cm, height=15.5*cm*2.6/6.6),
      P('What the fix is worth (model, not measurement)', H2),
      P(f'Ending free delivery alone cuts the loss from {inr(loss["A. Status quo"])} to {inr(loss["B. End free delivery"])} (volume falls about 7%). Adding the store cut makes night about <b>{inr(loss["C. B + right-size stores (3/3/2/2)"])}</b> positive if demand moves to the remaining stores. If a fifth of night demand is lost in the move, it is still about <b>{inr(loss["C2. Same, but 20% of night demand lost"])}</b> positive. Switching night off entirely would stop the loss but give up the customers.'),
      P('Risks and what would change my mind', H2),
      P('The store-cut scenarios assume demand moves to the remaining stores, and nothing in this data tests that: run a 4-week pilot in Gurugram first. The experiment shows an eight-week effect only. Night volume is slipping slowly (about 3,950 orders in launch week to about 3,540 in week 8), so a novelty fade could shrink the base further. If a cheaper night rider rate than ₹58 can be negotiated, break-even drops and more stores survive.'),
      PageBreak()]

# ---------------- REPORT
S += [P('Analysis report', H1), P('What was built: SQL (DuckDB) that cleans 340,249 raw order rows and answers the 12 questions, a Streamlit dashboard, and this report. Every number is produced by <font name="Courier">run_all.py</font> from the SQL files in the repo.', B),
      P('1. Data cleaning', H2),
      tbl([['Issue', 'Finding', 'Treatment'],
           ['Mixed time zones', f'{q["q11"].iloc[0,0]:,} raw rows are legacy_pos stamped UTC (trailing Z); app rows are IST', 'UTC + 5:30 → IST before any night/day split or launch cut-off'],
           ['Duplicates', f'{q["q10"].duplicate_rows_removed[0]:,} rows: the same order logged by both systems (identical after the time shift; 123 refund rows and 17 test rows among them)', 'One row per order_id (app row kept)'],
           ['City spellings', '13 spellings (Bombay, Gurgaon, BLR, Hyd, lower case, trailing spaces …)', 'Mapped to 4 cities'],
           ['Test orders', '917 rows, customer C_TEST_QA, GMV ₹1', 'Dropped'],
           ['Cancelled / refunds', '8,793 cancelled rows; refund rows are `<id>-R`lt;id`<id>-R`gt;-R, negative GMV, stamped 6 hours after the order', 'Cancelled dropped; refunds linked to the original order and take its city, night/day and launch date'],
           ], [3.0*cm, 7.8*cm, 6.2*cm]),
      P('Result: <b>316,981</b> cleaned delivered orders; <b>173,726</b> of them since launch (29,343 night, 144,383 day).', B),
      P('2. The 12 answers', H2)]
a = lambda d, c, k: q[d].set_index('daypart')[c][k]
rows = [['#', 'Question', 'Answer'],
 ['1', 'Delivered orders after cleaning', f'{q["q01"].iloc[0,0]:,}'],
 ['2', 'Net GMV since launch by city (ranked)', '; '.join(f'{i+1}. {r.city} {inr(r.net_gmv)}' for i, r in enumerate(q['q02'].itertuples()))],
 ['3', 'Night share of orders', f'{q["q03"].night_share_pct[0]}%'],
 ['4', 'AOV night / day', f'₹{a("q04","aov_gmv","night")} / ₹{a("q04","aov_gmv","day")}'],
 ['5', 'On-time % night / day', f'{a("q05","on_time_pct","night")}% / {a("q05","on_time_pct","day")}%'],
 ['6', 'Contribution margin per order, night / day', f'{a("q06","cm_per_order","night"):+.2f} / {a("q06","cm_per_order","day"):+.2f}'],
 ['7', 'Most negative city per night order', f'{q["q07"].iloc[0].city} ({q["q07"].iloc[0].cm_per_night_order:+.2f}); then Gurugram −50.65, Mumbai −9.41, Bengaluru −1.77'],
 ['8', 'Night repeat rate', f'{q["q08"].night_repeat_pct[0]}% ({int(q["q08"].repeaters[0]):,} of {q["q08"].night_customers[0]:,})'],
 ['9', 'Refund rate night / day', f'{a("q09","refund_rate_pct","night")}% / {a("q09","refund_rate_pct","day")}%'],
 ['10', 'Duplicate rows removed', f'{q["q10"].duplicate_rows_removed[0]:,}'],
 ['11', 'Raw rows stamped UTC', f'{q["q11"].iloc[0,0]:,}'],
 ['12', 'Night orders per assigned user, free vs control; lift', f'{e.night_orders_per_user.free_delivery} vs {e.night_orders_per_user.control}; +{lift}%']]
S += [tbl(rows, [0.8*cm, 6.4*cm, 9.8*cm]),
      P('3. How the margin was built', H2),
      P('Net revenue = 22% × (GMV − discount) + delivery fee. Costs: rider cost by order hour (₹58 for hours 0–3), ₹7 packaging, and ₹2,300 per night-enabled store per night for all 56 nights, including nights a store had no orders (₹20,60,800 in total, charged to night orders only). Per city the store cost is 4 stores × 56 nights × ₹2,300 = ₹5,15,200. Refunds are reported separately (questions 2 and 9) and not deducted from contribution margin, because the brief defines margin after discounts only. If refunds were deducted, night margin would be lower still.', B),
      KeepTogether([P('4. Where night loses money', H2), Image('c1.png', width=15.5*cm, height=15.5*cm*2.9/6.6),
      tbl([['City', 'Night orders', 'Orders / store-night', 'Contribution before store', 'Store cost', 'CM per night order'],
           *[[r.city, f'{r.night_orders:,.0f}', f'{be.set_index("city").orders_per_store_night[r.city]}', inr(r.contrib_before_store), inr(r.night_store_cost), f'{r.cm_per_night_order:+.2f}'] for r in q['q07'].itertuples()]],
          [2.4*cm, 2.4*cm, 2.8*cm, 3.6*cm, 2.6*cm, 3.2*cm])]),
      P('Every hour of the night earns about ₹48–49 per order before store cost, and on-time is flat at 79–81% across hours, so no hour is the problem; volume is. Hour 0 carries 42% of night orders and hour 3 only 10%.', B),
      P('5. Experiment', H2),
      P(f'All 42,000 customers were assigned on 28 Sep (21,098 free delivery, 20,902 control). Rates use every assigned user, including those with no night order. Free delivery: {e.night_orders_per_user.free_delivery} night orders per user; control: {e.night_orders_per_user.control}; lift <b>+{lift}%</b> (Welch t = 6.4, p ≈ 2e-10; bootstrap 95% interval +10.2% to +20.0%; see <font name="Courier">experiment_stats.py</font>). Free-group night orders carry a ₹0 fee against ₹25, so contribution per night order falls from ₹{f.cm_before_store_per_order.control:.2f} to ₹{f.cm_before_store_per_order.free_delivery:.2f} and night contribution per assigned user from ₹{e.night_cm_per_user.control:.2f} to ₹{e.night_cm_per_user.free_delivery:.2f}. Day orders per user are {e.day_orders_per_user.control} vs {e.day_orders_per_user.free_delivery}: no sign the offer pulls orders out of the day.', B),
      P('6. Assumptions and limits', H2),
      P('• Night/day and the launch cut-off use the order timestamp in IST; refunds follow the original order. • Store cost is charged to night orders as one pool, so city figures assume each city bears its own 4 stores. • No night orders exist before launch, so there is no before/after comparison, only the experiment. • Scenarios B to D are a model on measured unit economics and are not tested. • The dataset is synthetic; real-world effects (rider supply at night, weather) are not in it.', B),
      P('Repo and dashboard links are in the submission form. Built with Claude as an AI assistant; every query was reviewed and reproduced independently in pandas.', SM)]
doc.build(S)
