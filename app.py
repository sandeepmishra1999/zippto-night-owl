"""Zippto Night Owl: dashboard. Reads the small CSVs in outputs/ (produced by run_all.py + scenarios.py)."""
import pandas as pd, altair as alt, streamlit as st
from pathlib import Path

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
O = Path(__file__).parent / "outputs"
rd = lambda n: pd.read_csv(O / f"{n}.csv")
DAY, NIGHT = "#257de0", "#f47230"          # validated categorical slots 1 and 2
COLORS = alt.Scale(domain=["day", "night"], range=[DAY, NIGHT])
inr = lambda v: f"₹{v:,.0f}" if v >= 0 else f"−₹{-v:,.0f}"

q = {k: rd(k) for k in ["q01","q02","q03","q04","q05","q06","q07","q08","q09","q10","q11","q12"]}
sc, be, ex, fee = rd("scenarios"), rd("x_breakeven"), rd("x_experiment"), rd("x_night_fee")
wk, hr = rd("x_weekly"), rd("x_hourly")
night6 = q["q06"].set_index("daypart")

st.title("Zippto Night Owl: should night delivery continue?")
st.caption("Night = 00:00–04:00 IST · Since launch = 28 Sep – 22 Nov 2026 (56 nights) · Cleaned, delivered orders · All figures in ₹")

c = st.columns(4)
c[0].metric("Night CM per order", f"{night6.loc['night','cm_per_order']:+.2f}", help="After rider, packaging and ₹20.6 lakh night store cost")
c[1].metric("Day CM per order", f"{night6.loc['day','cm_per_order']:+.2f}")
c[2].metric("Night loss, 8 weeks", inr(sc.loc[0, "night_profit"]))
c[3].metric("Free-delivery lift (night orders/user)", f"+{q['q12'].lift_vs_control_pct[1]:.2f}%")

t1, t2, t3, t4, t5 = st.tabs(["The 12 answers", "Night economics", "Free-delivery experiment", "What to do (scenarios)", "Method"])

with t1:
    nm = lambda d, col, dp: q[d].set_index("daypart")[col][dp]
    rows = [
     (1, "Delivered orders after cleaning (16 weeks)", f"{q['q01'].iloc[0,0]:,}"),
     (2, "Net GMV since launch, ranked", " > ".join(f"{r.city} {inr(r.net_gmv)}" for r in q["q02"].itertuples())),
     (3, "Night share of orders", f"{q['q03'].night_share_pct[0]}%"),
     (4, "AOV night / day", f"{inr(nm('q04','aov_gmv','night'))} / {inr(nm('q04','aov_gmv','day'))}"),
     (5, "On-time % night / day", f"{nm('q05','on_time_pct','night')}% / {nm('q05','on_time_pct','day')}%"),
     (6, "Contribution margin per order night / day", f"{nm('q06','cm_per_order','night'):+.2f} / {nm('q06','cm_per_order','day'):+.2f}"),
     (7, "Most negative city, night CM/order", f"{q['q07'].iloc[0].city} ({q['q07'].iloc[0].cm_per_night_order:+.2f})"),
     (8, "Night repeat rate", f"{q['q08'].night_repeat_pct[0]}%"),
     (9, "Refund rate night / day", f"{nm('q09','refund_rate_pct','night')}% / {nm('q09','refund_rate_pct','day')}%"),
     (10, "Duplicate rows removed", f"{q['q10'].duplicate_rows_removed[0]:,}"),
     (11, "Raw rows stamped in UTC", f"{q['q11'].iloc[0,0]:,}"),
     (12, "Night orders per assigned user (free / control), lift",
          f"{q['q12'].night_orders_per_user[1]} / {q['q12'].night_orders_per_user[0]}  →  +{q['q12'].lift_vs_control_pct[1]}%"),
    ]
    st.dataframe(pd.DataFrame(rows, columns=["#", "Question", "Answer"]), hide_index=True, width="stretch")
    st.caption("Each answer's SQL is in the repo: sql/q01.sql … sql/q12.sql")

with t2:
    a, b = st.columns(2)
    d = q["q07"].copy(); d["profit_before_store"] = d.contrib_before_store; d["after_store"] = d.contrib_before_store - d.night_store_cost
    with a:
        st.subheader("Night profit by city, after store cost (₹)")
        ch = alt.Chart(d).mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, color=NIGHT).encode(
            y=alt.Y("city:N", sort="x", title=None), x=alt.X("after_store:Q", title="₹, 8 weeks"),
            tooltip=["city", alt.Tooltip("after_store:Q", format=",.0f"), "night_orders", alt.Tooltip("cm_per_night_order:Q", format="+.2f")])
        st.altair_chart(ch, width="stretch")
    with b:
        st.subheader("Orders per store-night vs break-even")
        m = be.melt("city", ["orders_per_store_night", "breakeven_orders_per_store_night"], "measure", "value")
        m["measure"] = m.measure.map({"orders_per_store_night": "actual", "breakeven_orders_per_store_night": "break-even"})
        ch = alt.Chart(m).mark_bar(cornerRadiusTopRight=4).encode(
            x=alt.X("city:N", title=None), xOffset="measure:N", y=alt.Y("value:Q", title="orders per store per night"),
            color=alt.Color("measure:N", scale=alt.Scale(domain=["actual", "break-even"], range=[NIGHT, "#9c9c9c"])),
            tooltip=["city", "measure", "value"])
        st.altair_chart(ch, width="stretch")
    st.markdown("Every night order earns about **₹49** after rider and packaging. Each store-night costs **₹2,300**, so a store needs about **47 orders a night**. Bengaluru is at 45, Mumbai at 40, Gurugram and Hyderabad at about 23.")
    st.subheader("Weekly orders: night is additive, day did not move")
    w = wk.melt("week", ["day_orders", "night_orders"], "daypart", "orders"); w["daypart"] = w.daypart.str.replace("_orders", "")
    st.altair_chart(alt.Chart(w).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=40)).encode(
        x=alt.X("week:T", title=None), y=alt.Y("orders:Q", scale=alt.Scale(zero=True)), color=alt.Color("daypart:N", scale=COLORS),
        tooltip=["week:T", "daypart", "orders"]), width="stretch")
    st.subheader("Night by hour (IST)")
    st.dataframe(hr, hide_index=True, width="stretch")

with t3:
    e = ex.set_index("experiment_group"); f = fee.set_index("experiment_group")
    a, b, c3 = st.columns(3)
    a.metric("Night orders per user", f"{e.night_orders_per_user.free_delivery}", f"{q['q12'].lift_vs_control_pct[1]:+.2f}% vs control")
    b.metric("Night CM per order (before store)", f"₹{f.cm_before_store_per_order.free_delivery:.2f}", f"{f.cm_before_store_per_order.free_delivery-f.cm_before_store_per_order.control:+.2f} vs control", delta_color="inverse")
    c3.metric("Night CM per assigned user", f"₹{e.night_cm_per_user.free_delivery:.2f}", f"{e.night_cm_per_user.free_delivery-e.night_cm_per_user.control:+.2f} vs control")
    st.markdown(f"Free delivery brings **~{(e.night_orders_per_user.free_delivery-e.night_orders_per_user.control)*e.users.free_delivery:,.0f} extra night orders**, but each order gives up the ₹25 fee. Net effect on night contribution: **{inr((e.night_cm_per_user.free_delivery-e.night_cm_per_user.control)*e.users.free_delivery)}** over the 8 weeks. Day orders per user are flat ({e.day_orders_per_user.control} vs {e.day_orders_per_user.free_delivery}).")
    st.dataframe(ex, hide_index=True, width="stretch")

with t4:
    st.subheader("Scenarios, 8 launch weeks (a model, not a measurement)")
    s = sc.copy()
    st.altair_chart(alt.Chart(s).mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4).encode(
        y=alt.Y("scenario:N", sort=None, title=None), x=alt.X("night_profit:Q", title="Night profit after store cost (₹)"),
        color=alt.condition("datum.night_profit < 0", alt.value("#ec4647"), alt.value("#257de0")),
        tooltip=["scenario", alt.Tooltip("night_profit:Q", format=",.0f"), "note"]), width="stretch")
    st.dataframe(s.rename(columns={"night_profit": "night_profit_inr"}), hide_index=True, width="stretch")
    st.markdown("**Recommendation:** end free delivery now; cut night stores in Gurugram and Hyderabad to 2 each and Bengaluru and Mumbai to 3 each; re-test at week 12 with a hard stop-loss. Switch off night in any city that is still below break-even after that.")

with t5:
    st.markdown("""
**Cleaning.** `legacy_pos` timestamps end in Z (UTC), so +5:30 gives IST. Every order was logged twice (once by each system) and the two match exactly after the shift, so one row per `order_id` is kept. City spellings map to 4 cities. Test orders are dropped. Refund rows (`<id>-R`) link to the original order and take its city, night/day and launch date.

**Definitions.** Night = IST hour 0–3. Net revenue = 22% × (GMV − discount) + delivery fee. Rider cost by order hour, ₹7 packaging, ₹2,300 per night-enabled store per night (16 stores × 56 nights), all charged to night orders including empty store-nights. Refunds are not deducted from contribution margin (the brief defines it after discounts only).

**Repo:** `sql/` (cleaning + one file per question), `run_all.py`, `scenarios.py`, `app.py`.
""")
