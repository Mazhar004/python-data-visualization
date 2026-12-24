"""Interactive charts for contact rankings, call outcomes and hourly activity."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.figconfig import Ranking

COLORS = {"Incoming": "#1671B5", "Outgoing": "#CF6A16"}


def _bar(data: pd.DataFrame, **options) -> go.Figure:
    fig = px.bar(
        data,
        barmode="group",
        color_discrete_map=COLORS,
        color_discrete_sequence=list(COLORS.values()),
        category_orders={"Direction": list(COLORS)},
        **options,
    )
    fig.update_layout(
        legend=dict(orientation="h", y=1.03, yanchor="bottom", title_text=""),
        height=360,
        margin=dict(l=0, r=12, t=12, b=0),
    )
    return fig


def ranking_chart(data: pd.DataFrame, ranking: Ranking) -> go.Figure:
    names = data["Name"].unique()
    fig = _bar(
        data,
        x=ranking.unit,
        y="Name",
        orientation="h",
        color="Direction" if ranking.by_direction else None,
        hover_data={ranking.unit: ":,d" if ranking.unit == "Calls" else ":,.2f"},
    )
    fig.update_yaxes(title=None, categoryorder="array", categoryarray=names[::-1])
    fig.update_layout(height=max(240, 42 * len(names) + 88))
    return fig


def hourly_chart(answered: pd.DataFrame) -> go.Figure:
    hourly = answered.groupby([answered["Date"].dt.hour.rename("Hour"), "Direction"])
    data = hourly.size().reset_index(name="Calls")
    fig = _bar(data, x="Hour", y="Calls", color="Direction")
    fig.update_xaxes(title="Hour of day", range=[-0.5, 23.5], dtick=3)
    return fig


def status_chart(calls: pd.DataFrame) -> go.Figure:
    counts = calls.groupby(["Status", "Direction"]).size().reset_index(name="Calls")
    return _bar(counts, x="Calls", y="Status", orientation="h", color="Direction")
