"""Dashboard controls, accessible tables and exports."""

import streamlit as st

from covid_fig import ranking_chart, trend_chart
from utils import LABELS, RECOVERY_END, country_ranking, country_trends


def show_data(frame, name):
    st.download_button(
        f"Download {name} (CSV)",
        frame.to_csv(index=False).encode("utf-8"),
        file_name=f"covid-{name}.csv",
        mime="text/csv",
        on_click="ignore",
    )
    with st.expander(f"View {name} data"):
        st.dataframe(frame, hide_index=True, width="stretch")


def show_trends(data):
    countries = sorted(data.index.unique("Country"))
    left, middle, right = st.columns([2, 2, 3])
    selected = left.multiselect(
        "Countries and regions",
        countries,
        default=["Bangladesh", "Pakistan"],
        max_selections=6,
    )
    metrics = middle.multiselect(
        "Measures", list(LABELS), default=["Confirmed"], format_func=LABELS.get
    )
    start, end = right.slider(
        "Date range",
        data.columns[0],
        data.columns[-1],
        (data.columns[0], data.columns[-1]),
        format="DD MMM YYYY",
    )
    if not selected or not metrics:
        st.info("Select at least one location and one measure to draw the chart.")
        return

    trends = country_trends(data, selected, metrics, start, end)
    if "Recovered" in metrics and end > RECOVERY_END:
        st.info(
            "Recovery reporting ends on 4 August 2021. Later dates have no recovery data."
        )
    if trends.empty:
        return

    st.plotly_chart(trend_chart(trends), width="stretch", config={"scrollZoom": False})
    export = trends.T.rename(columns=LABELS, level="Dataset")
    export.columns = [f"{country} · {label}" for label, country in export.columns]
    show_data(export.rename_axis("Date").reset_index(), "trends")


def show_ranking(data):
    left, middle, right = st.columns([2, 3, 2])
    metric = left.selectbox("Rank by", list(LABELS), format_func=LABELS.get)
    last = data.columns[-1]
    if metric == "Recovered":
        last = min(last, RECOVERY_END)
    day = middle.slider(
        "Reporting date", data.columns[0], last, last, format="DD MMM YYYY"
    )
    limit = right.selectbox("Top locations", [5, 10, 15, 20, 25, 30], index=1)
    ranking = country_ranking(data, metric, day, limit)
    if ranking.empty:
        st.info("No reports for that date. Choose another reporting date.")
        return

    st.caption(
        f"{LABELS[metric]} reported through {day:%d %B %Y} across all locations."
    )
    st.plotly_chart(ranking_chart(ranking, metric), width="stretch")
    show_data(ranking.assign(Date=day, Measure=LABELS[metric]), "ranking")
