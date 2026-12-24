"""Plot monthly deposit rates with a shared hover readout."""

import pandas as pd
import plotly.graph_objects as go

COLORS = ["#1671B5", "#CF6A16", "#008573", "#8256BC", "#BA4065", "#977513"]


def line_fig_gen(chart: pd.DataFrame) -> go.Figure:
    """Plot one line per bank or term and keep isolated observations visible."""
    fig = go.Figure()
    for i, (label, values) in enumerate(chart.items()):
        fig.add_scatter(
            x=chart.index,
            y=values,
            name=label,
            mode="lines+markers",
            marker={"size": 4},
            line={"color": COLORS[i % len(COLORS)], "width": 2},
            hovertemplate="%{fullData.name} · %{y:.3f}%<extra></extra>",
        )

    fig.update_layout(
        hovermode="x unified",
        xaxis={"hoverformat": "%b %Y"},
        yaxis={"title": "Deposit rate", "ticksuffix": "%"},
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom"},
        margin={"t": 20, "b": 20, "l": 10, "r": 10},
    )
    if len(chart) <= 6:
        fig.update_xaxes(tickvals=chart.index, tickformat="%b %Y")
    return fig
