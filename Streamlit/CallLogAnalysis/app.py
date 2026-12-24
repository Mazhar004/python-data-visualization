"""Explore the bundled synthetic call log."""

from pathlib import Path

import pandas as pd
import streamlit as st

from utils.figconfig import CONTACT, RANKINGS, SCHEDULE
from utils.figview import hourly_chart, ranking_chart, status_chart
from utils.preprocessing import read_calls
from utils.utils import direction_summary, rank_contacts

DATA_PATH = Path(__file__).parent / "data" / "Artifical_Call_Log_Data.csv"


@st.cache_data
def load_dataframe() -> pd.DataFrame:
    return read_calls(DATA_PATH)


st.set_page_config(page_title="Call log analysis", layout="wide")
st.title("Call log analysis")
st.caption(
    "Compare call patterns across saved contacts. The sample uses fictional calls "
    "with familiar names as labels. "
    "[View source](https://github.com/Mazhar004/python-data-visualization/tree/main/Streamlit/CallLogAnalysis)"
)

try:
    calls = load_dataframe()
except (OSError, KeyError, ValueError):
    st.error("Could not load the synthetic calls. Restore the bundled call log CSV.")
    st.stop()
if calls.empty:
    st.info("There are no saved contacts in this sample.")
    st.stop()
first, last = calls["Date"].min().date(), calls["Date"].max().date()
date_col, contacts_col, direction_col = st.columns([2, 2, 1])
start, end = date_col.slider(
    "Date range", first, last, (first, last), format="DD MMM YYYY"
)
contacts = contacts_col.multiselect(
    "Contacts", sorted(calls["Name"].unique()), placeholder="All contacts"
)
direction = direction_col.selectbox("Direction", ["Both", "Incoming", "Outgoing"])

filtered = calls[calls["Date"].dt.date.between(start, end)]
if contacts:
    filtered = filtered[filtered["Name"].isin(contacts)]
if direction != "Both":
    filtered = filtered[filtered["Direction"] == direction]
if filtered.empty:
    st.info("No calls match these filters. Widen the date range or clear the contacts.")
    st.stop()

view_col, options_col = st.columns([2, 1])
view = view_col.selectbox("Analysis", [*RANKINGS, SCHEDULE, CONTACT])
if view == CONTACT:
    name = options_col.selectbox("Contact", sorted(filtered["Name"].unique()))
    filtered = filtered[filtered["Name"] == name]
elif view in RANKINGS:
    top = options_col.selectbox("Top contacts", [5, 10, 20, "All"], index=1)
    limit = len(filtered) if top == "All" else top

answered = filtered[filtered["Status"] == "Answered"]
seconds = answered["Seconds"]
m1, m2, m3, m4 = st.columns(4)
m1.metric("Calls", f"{len(filtered):,}", border=True)
m2.metric("Answered", f"{len(answered):,}", border=True)
m3.metric("Talk time (min)", f"{seconds.sum() / 60:,.2f}", border=True)
m4.metric(
    "Average (sec)", f"{seconds.mean():,.1f}" if len(seconds) else "—", border=True
)

if view in RANKINGS:
    ranking = RANKINGS[view]
    data = rank_contacts(filtered, ranking, limit)
    if data.empty:
        st.info(
            "No calls match this analysis. Try both directions or another analysis."
        )
    else:
        st.plotly_chart(ranking_chart(data, ranking), width="stretch")
        with st.expander("Ranking data"):
            st.dataframe(data.round(2), hide_index=True, width="stretch")
else:
    if view == CONTACT:
        st.subheader("Call outcomes")
        st.dataframe(direction_summary(filtered), width="stretch")
        st.plotly_chart(status_chart(filtered), width="stretch")
        st.subheader(SCHEDULE)
    if answered.empty:
        st.info("There are no answered calls in this selection.")
    else:
        st.plotly_chart(hourly_chart(answered), width="stretch")

st.caption(
    "Metrics and CSV include all filtered calls, regardless of chart or rank. "
    "Talk time and average length use answered calls only."
)
st.download_button(
    "Download filtered calls (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered-calls.csv",
    mime="text/csv",
    on_click="ignore",
)
with st.expander("Filtered call records"):
    st.dataframe(filtered, hide_index=True, width="stretch")
