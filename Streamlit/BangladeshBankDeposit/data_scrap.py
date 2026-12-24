"""Optional refresh of the monthly tables published by Bangladesh Bank."""

import calendar
from datetime import datetime
from io import BytesIO
from pathlib import Path

import pandas as pd
import requests

from map_keys import BANK_GROUPS, DEPOSIT_LABELS, TERM_LABELS

URL = "https://www.bb.org.bd/en/index.php/financialactivity/interestdeposit"
DATA_DIR = Path(__file__).parent / "data"
MAX_PAGE_BYTES = 5 * 1024 * 1024


def df_format(dfs, date_val):
    """Validate the expected two-level header before combining monthly tables."""
    df = dfs[0]
    if (
        df.columns.nlevels != 2
        or df.columns[0] != ("Name of the Banks", "Name of the Banks")
        or not set(df.columns.get_level_values(0)[1:]).issubset(DEPOSIT_LABELS)
        or list(df.columns.get_level_values(1)[1:]) != list(TERM_LABELS)
    ):
        raise ValueError(f"Unexpected deposit table for {date_val:%Y-%m}")
    # A missing report can leave the table empty. Never relabel a different month.
    if not df.empty and str(df.iat[0, 0]).replace(" ", "") != date_val.strftime(
        "%B,%Y"
    ):
        raise ValueError(f"Unexpected report month for {date_val:%Y-%m}")
    df = df.iloc[1:].copy()
    df = df.loc[~df.iloc[:, 0].isin(BANK_GROUPS)].reset_index(drop=True)
    # Only allow bank codes and rate strings in the downloaded spreadsheet.
    codes = df.iloc[:, 0].astype("string")
    if not codes.str.fullmatch(r"[A-Za-z][A-Za-z0-9 .&()-]*", na=False).all():
        raise ValueError("Unexpected bank code")
    for col in df.columns[1:]:
        values = df[col].dropna().astype(str)
        if not values.str.fullmatch(r"[0-9. -]+").all():
            raise ValueError(f"Unexpected deposit rate for {date_val:%Y-%m}")
    df.insert(1, "Date", date_val)
    return df


def get_data(month, year):
    """Read one bounded HTTPS response without following redirects."""
    data = {
        "select_month": calendar.month_name[month],
        "select_year": year,
        "bank_deposit_rate_submit": "Search",
    }
    with requests.post(
        URL, data=data, timeout=(5, 20), allow_redirects=False, stream=True
    ) as response:
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError(f"Unexpected HTTP status {response.status_code}")

        page = BytesIO()
        for chunk in response.iter_content(chunk_size=64 * 1024):
            if page.tell() + len(chunk) > MAX_PAGE_BYTES:
                raise ValueError("Deposit page exceeds the 5 MiB limit")
            page.write(chunk)
        page.seek(0)
        return pd.read_html(page, flavor="lxml", match="Savings Deposit")


def get_all_data():
    """Collect published monthly reports through the current month."""
    all_df = []
    for month in pd.date_range("2013-01-01", datetime.now(), freq="MS"):
        df = df_format(get_data(month.month, month.year), month)
        if not df.empty:
            all_df.append(df)
    if not all_df:
        raise ValueError("No deposit rates were available")
    return all_df


def convert_cell(cell):
    """Use a range's midpoint and leave unreported rates missing."""
    try:
        return float(cell)
    except (ValueError, TypeError):
        try:
            a, b = map(float, cell.split("-"))
            return (a + b) / 2
        except (ValueError, TypeError, AttributeError):
            return float("nan")


def data_process(main_df):
    """Convert rate columns while retaining bank codes and report dates."""
    processed = main_df.copy()
    for col in main_df.columns[2:]:
        processed[col] = main_df[col].map(convert_cell)
    return processed


def data_store(main_df, processed_df):
    """Save dated snapshots separately from the dashboard's bundled input."""
    DATA_DIR.mkdir(exist_ok=True)
    current_date = datetime.now().strftime("%d %b %Y")
    main_df.to_csv(DATA_DIR / f"Original_{current_date}.csv", index=False)
    processed_df.to_csv(DATA_DIR / f"Processed_{current_date}.csv", index=False)


def main():
    main_df = pd.concat(get_all_data(), ignore_index=True)
    processed_df = data_process(main_df)
    data_store(main_df, processed_df)


if __name__ == "__main__":
    main()
