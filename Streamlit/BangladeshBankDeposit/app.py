"""Explore historical Bangladesh Bank deposit rates from the bundled snapshot."""

from pathlib import Path

import pandas as pd
import streamlit as st

from fig_generate import line_fig_gen
from map_keys import BANK_ABBREVIATION, BANK_GROUPS, DEPOSIT_LABELS, TERM_LABELS

DATA_PATH = Path(__file__).parent / "data" / "Processed_11 Aug 2023.csv"
SOURCE = "https://www.bb.org.bd/en/index.php/financialactivity/interestdeposit"


@st.cache_data
def load_rates(path: Path) -> pd.DataFrame:
    """Keep the bank codes distinct and preserve missing months for the chart."""
    df = pd.read_csv(path, header=[0, 1], index_col=[0, 1])
    df.index.names = ["Bank", "Month"]
    df.columns.names = ["Deposit type", "Term or amount"]
    df = df.drop(index=BANK_GROUPS, level="Bank", errors="ignore")
    rates = df.melt(ignore_index=False, value_name="Rate (%)").reset_index()
    rates["Month"] = pd.to_datetime(rates["Month"], format="%Y-%m-%d")
    rates["Deposit type"] = rates["Deposit type"].replace(DEPOSIT_LABELS)
    rates["Term or amount"] = rates["Term or amount"].replace(TERM_LABELS)
    return rates


def bank_label(code: str) -> str:
    return BANK_ABBREVIATION.get(code, code)


st.set_page_config(page_title="Bangladesh deposit rates", layout="wide")
st.title("Bangladesh deposit rates")
try:
    rates = load_rates(DATA_PATH)
except (OSError, ValueError, KeyError):
    st.error("Could not load the deposit rates. Restore the bundled CSV and reload.")
    st.stop()
if rates.empty:
    st.info("The deposit rate file has no observations.")
    st.stop()

months = sorted(rates["Month"].unique())
banks = sorted(rates["Bank"].unique(), key=bank_label)
st.caption(
    f"Historical annual rates from [Bangladesh Bank]({SOURCE}) · "
    f"{months[0]:%b %Y} – {months[-1]:%b %Y} · {len(banks)} banks"
)

mode_col, type_col, period_col = st.columns([1, 1, 2])
mode = mode_col.selectbox("Compare", ["Banks", "Terms at one bank"])
by_bank = mode == "Banks"
deposit = type_col.selectbox("Deposit type", list(DEPOSIT_LABELS.values()))
start, end = period_col.select_slider(
    "Reporting months",
    options=months,
    value=(months[0], months[-1]),
    format_func=lambda month: month.strftime("%b %Y"),
)

product = rates.loc[rates["Deposit type"] == deposit]
terms = product["Term or amount"].unique().tolist()
term_label = "Amount (BDT)" if deposit == "Special notice deposit (SND)" else "Term"
bank_col, term_col = st.columns([2, 1])
if by_bank:
    selected = bank_col.multiselect(
        "Banks",
        banks,
        default=[code for code in ("AGRANI", "BRAC", "SONALI") if code in banks],
        format_func=bank_label,
        placeholder="Select banks to compare",
    )
else:
    selected = [bank_col.selectbox("Bank", banks, format_func=bank_label)]

if len(terms) == 1:
    selected_terms = terms
    term_col.caption("Savings accounts have a single rate per bank and month.")
elif by_bank:
    selected_terms = [term_col.selectbox(term_label, terms)]
else:
    selected_terms = term_col.multiselect(term_label, terms, default=terms[:3])

if not selected:
    st.info("Choose at least one bank to view the rates.")
    st.stop()
if not selected_terms:
    st.info("Choose at least one term or amount to view the rates.")
    st.stop()

filtered = product.loc[
    product["Month"].between(start, end)
    & product["Bank"].isin(selected)
    & product["Term or amount"].isin(selected_terms)
].dropna(subset=["Rate (%)"])
if filtered.empty:
    st.info("No rates were reported for this selection. Try other months or banks.")
    st.stop()

series = "Bank" if by_bank else "Term or amount"
order = selected if by_bank else selected_terms
chart = filtered.pivot(index="Month", columns=series, values="Rate (%)")
missing = [key for key in order if key not in chart]
if missing:
    st.info("No rates in this period for " + ", ".join(missing) + ".")
chart = chart.reindex(
    index=pd.date_range(start, end, freq="MS"),
    columns=[key for key in order if key in chart],
)

values = filtered["Rate (%)"]
count, low, middle, high = st.columns(4)
count.metric("Reported rates", f"{values.size:,}", border=True)
low.metric("Lowest rate", f"{values.min():.3f}%", border=True)
middle.metric("Median rate", f"{values.median():.3f}%", border=True)
high.metric("Highest rate", f"{values.max():.3f}%", border=True)

context = selected_terms[0] if by_bank else bank_label(selected[0])
st.subheader(deposit if by_bank and len(terms) == 1 else f"{deposit} · {context}")
st.plotly_chart(line_fig_gen(chart), width="stretch", config={"scrollZoom": False})
st.caption(
    "Gaps indicate missing reports. Select a legend entry to hide or show a line."
)

export = filtered.sort_values(["Month", "Bank"], ascending=[False, True]).copy()
export.insert(2, "Bank name", export["Bank"].map(bank_label))
export["Month"] = export["Month"].dt.date
st.download_button(
    "Download filtered rates (CSV)",
    data=export.to_csv(index=False, float_format="%.3f"),
    file_name=f"deposit-rates-{start:%Y-%m}-{end:%Y-%m}.csv",
    mime="text/csv",
    on_click="ignore",
)
with st.expander("View reported rates"):
    st.dataframe(export, hide_index=True, width="stretch")
