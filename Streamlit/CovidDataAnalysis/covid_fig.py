"""Plotly figures for cumulative reports and point-in-time rankings."""

import plotly.express as px
import plotly.graph_objects as go

from utils import LABELS

COLORS = ["#2878C7", "#D97706", "#008578", "#9456BB", "#C84468", "#588324"]
DASHES = {"Confirmed": "solid", "Death": "dot", "Recovered": "dash"}


def trend_chart(trends):
    figure = go.Figure()
    countries = trends.index.unique("Country").tolist()
    for (metric, country), row in trends.iterrows():
        values = row.dropna()
        color = COLORS[countries.index(country) % len(COLORS)]
        figure.add_scatter(
            x=values.index.tolist(),
            y=values.tolist(),
            name=f"{country} · {LABELS[metric]}",
            mode="lines" if len(values) > 1 else "markers",
            line=dict(color=color, dash=DASHES[metric], width=2.5),
            hovertemplate="%{y:,}<extra>%{fullData.name}</extra>",
        )
    figure.update_layout(
        hovermode="x unified",
        yaxis=dict(
            title="Cumulative count", rangemode="tozero", separatethousands=True
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.03),
        margin=dict(t=20, b=20, l=10, r=10),
    )
    # Avoid sub-millisecond ticks around midnight for a single report.
    if len(trends.columns) == 1:
        day = trends.columns[0]
        figure.update_xaxes(tickvals=[day], ticktext=[day.strftime("%d %b %Y")])
    return figure


def ranking_chart(ranking, metric):
    figure = px.bar(
        ranking,
        x="Count",
        y="Country",
        orientation="h",
        color_discrete_sequence=[COLORS[0]],
        labels={"Count": LABELS[metric], "Country": "Location"},
    )
    figure.update_traces(hovertemplate="%{y} · %{x:,}<extra></extra>")
    figure.update_layout(
        yaxis=dict(autorange="reversed", title=None, type="category"),
        height=max(340, 30 * len(ranking) + 70),
        margin=dict(t=5, b=20, l=10, r=10),
    )
    return figure
