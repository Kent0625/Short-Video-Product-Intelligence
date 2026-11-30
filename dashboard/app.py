from pathlib import Path
import sys

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.experiments import compare, users_per_arm

TABLES = ROOT / "reports/tables"
st.set_page_config(page_title="Short-form video | Product intelligence", layout="wide")
st.title("Short-form video product intelligence")


def table(name):
    return pd.read_csv(TABLES / f"{name}.csv")


def trend(frame, y, label, percent=False):
    axis = alt.Axis(format=".0%" if percent else ".2f")
    chart = alt.Chart(frame).mark_line(point=True, color="#007c78").encode(
        x=alt.X("day:T", title="Collection date"),
        y=alt.Y(f"{y}:Q", title=label, axis=axis, scale=alt.Scale(zero=False)),
        tooltip=["day:T", alt.Tooltip(y, format=".2%" if percent else ".2f"), "exposures:Q", "observed_users:Q"])
    st.altair_chart(chart, width="stretch")


page = st.sidebar.radio("Analysis", ["Engagement", "Completion change", "Exposure bias", "Experiment simulator", "Skip prediction", "Monitoring"])
st.sidebar.caption("Kuaishou · KuaiRand-Pure · April 8 – May 8, 2022")
if page == "Engagement":
    st.header("Engagement in the candidate pool")
    source = st.radio("Exposure source", ["Standard", "Random insertion"], horizontal=True)
    daily = table("daily").query("is_rand == @flag", local_dict={"flag": int(source == "Random insertion")}).copy()
    metric = st.selectbox("Daily metric", ["meaningful_views_per_user","meaningful_rate","completion_rate","quick_skip_rate","avg_watch_seconds","like_rate","share_rate","follow_rate","negative_rate","mean_distinct_creators_per_user"])
    label = metric.replace("_"," ").capitalize()
    trend(daily, metric, label, metric.endswith("rate"))
    st.caption("A meaningful view reaches 18 seconds or the end of a shorter clip. Users enter each source's denominator on days with a logged exposure from that source.")
    with st.expander("Daily denominators and observed returns"):
        st.dataframe(daily, hide_index=True)
        st.dataframe(table("cohorts"), hide_index=True)
        st.caption("Return means another candidate-pool exposure on the exact day. Blank cells have incomplete follow-up.")
elif page == "Completion change":
    st.header("What moved weekly completion?")
    st.write("Standard exposures, April 25–May 1 compared with May 2–8. Contributions add to the change in percentage points.")
    frame = table("decomposition")
    for column, label, slot in zip(["within_pp","mix_pp"], ["Within-surface change","Surface mix change"], st.columns(2)):
        slot.metric(label, f"{frame[column].sum():+.2f} pp")
    chart = frame.melt(id_vars="tab",value_vars=["mix_pp","within_pp"],var_name="component",value_name="points")
    st.altair_chart(alt.Chart(chart).mark_bar().encode(y="tab:N", x=alt.X("points:Q",title="Contribution (pp)"), color="component:N",tooltip=["tab","component","points"]),width="stretch")
    st.dataframe(frame, hide_index=True)
elif page == "Exposure bias":
    st.header("How much does the comparison population matter?")
    st.write("The first table pools exposures from April 22–May 8. The second pairs observations within person, day and feed surface, then gives each paired user equal weight.")
    st.dataframe(table("same_window"), hide_index=True)
    paired = table("matched").iloc[0]
    st.metric("Matched meaningful-view gap · random minus standard", f"{100*paired.difference:+.2f} pp")
    st.caption(f"{int(paired.paired_users):,} paired users · approximate user-level 95% interval {(paired.difference-1.96*paired.user_se)*100:.2f} to {(paired.difference+1.96*paired.user_se)*100:.2f} pp. Eligibility and item selection limit causal interpretation.")
    st.subheader("Uniform draws from two duration bands")
    pool = table("random_pool").iloc[0]
    st.write(f"Within randomized slots, short-pool draws received likes on {pool.short_rate:.3%} of exposures and medium-pool draws on {pool.medium_rate:.3%}.")
    st.caption(f"Difference {100*pool.difference:+.3f} pp. User-clustered 95% interval {100*(pool.difference-1.96*pool.cluster_se):.3f} to {100*(pool.difference+1.96*pool.cluster_se):.3f} pp. The two pools also differ in creators and subject matter.")
elif page == "Experiment simulator":
    st.header("Discovery-feed experiment simulator")
    st.caption("Hypothetical user-level outcomes. One binary response per assigned user over seven days.")
    columns = st.columns(2)
    inputs = []
    for column, name, initial in zip(columns, ["Control","Discovery"], [40.0,42.0]):
        n = column.number_input(f"{name} users", 10, 1000000, 5000, step=10)
        rate = column.slider(f"{name} success rate (%)", 0.0, 100.0, initial, .1)
        inputs.extend([n, round(n*rate/100)])
    result = compare(*inputs)
    a,b,c = st.columns(3)
    a.metric("Absolute difference", f"{100*result['difference']:+.2f} pp")
    lift = result["lift"]
    b.metric("Relative lift", "Undefined" if lift is None else f"{lift:+.2%}")
    c.metric("95% interval (pp)", f"{100*result['lower']:.2f} to {100*result['upper']:.2f}")
    st.write(f"Fisher two-sided p = {result['p']:.4g}. Sample ratio mismatch p = {result['srm_p']:.4g} against 50/50 allocation.")
    st.caption(f"Planning example: {users_per_arm(.40,.42):,} users per arm for a 40% to 42% change, 80% power and two-sided 5% alpha. Review guardrails before a launch decision.")
elif page == "Skip prediction":
    st.header("Can we identify a quick skip before exposure?")
    st.caption("Chronological holdout · standard recommendations · May 2–8. Precision and recall use a fixed 0.5 threshold. Average precision summarizes the precision–recall curve.")
    st.dataframe(table("models"), hide_index=True)
    st.subheader("Calibration by predicted-risk bin")
    st.altair_chart(alt.Chart(table("calibration")).mark_line(point=True).encode(x="predicted:Q", y="observed:Q", color="model:N", tooltip=["model","predicted","observed"]),width="stretch")
    st.dataframe(table("importance"), hide_index=True)
else:
    st.header("One-day-ahead completion monitor")
    source = st.radio("Exposure source", ["Standard","Random insertion"], horizontal=True)
    monitor = table("monitor")
    monitor = monitor[monitor.is_rand.eq(int(source=="Random insertion"))]
    chart = alt.Chart(monitor).encode(x="day:T")
    band = chart.mark_area(opacity=.15,color="#007c78").encode(y="lower_limit:Q",y2="upper_limit:Q")
    lines = chart.transform_fold(["completion_rate","expected"]).mark_line(point=True).encode(y="value:Q",color="key:N",tooltip=["day:T","key:N","value:Q"])
    alerts = chart.transform_filter(alt.datum.flagged == True).mark_point(color="#bd4125", size=100, filled=True).encode(y="completion_rate:Q")
    st.altair_chart(band+lines+alerts,width="stretch")
    st.caption("The previous seven days define the expected rate and three-standard-deviation band. Each collection phase starts a new baseline. Red points trigger investigation.")
    st.dataframe(monitor, hide_index=True)
