"""Compare historical COVID-19 reports in the bundled Johns Hopkins snapshot."""

from pathlib import Path

import streamlit as st

from covid_streamlit_view import show_ranking, show_trends
from utils import read_snapshot

DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "CoronaAffectedCountry/Plotly/data/full_stats.csv"
)


@st.cache_data
def load_data():
    return read_snapshot(DATA_PATH)


st.set_page_config(page_title="COVID-19 reports", layout="wide")
st.title("COVID-19 reports")
try:
    data = load_data()
except (OSError, KeyError, ValueError):
    st.error(
        "Could not load the historical reports. Restore the bundled full_stats.csv file."
    )
    st.stop()

st.caption(
    f"Historical cumulative counts · {data.columns[0]:%d %b %Y} – {data.columns[-1]:%d %b %Y} "
    f"· {len(data.index.unique('Country'))} locations · "
    "[Johns Hopkins CSSE](https://github.com/CSSEGISandData/COVID-19)"
)

trends, ranking = st.tabs(["Compare locations", "Global ranking"])
with trends:
    show_trends(data)
with ranking:
    show_ranking(data)
