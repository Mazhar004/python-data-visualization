"""Read the historical snapshot without treating missing reports as new counts."""

from datetime import date
from pathlib import Path

import pandas as pd

LABELS = {"Confirmed": "Confirmed cases", "Death": "Deaths", "Recovered": "Recoveries"}
RECOVERY_END = date(2021, 8, 4)


def read_snapshot(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, index_col=["Dataset", "Country"])
    data.columns = pd.to_datetime(data.columns, format="%Y-%m-%d").date
    data = data.sort_index(axis="columns").astype("Int64")
    # The archive switches all recovery series to placeholders after this date.
    data.loc["Recovered", data.columns > RECOVERY_END] = pd.NA
    return data


def country_trends(data, countries, metrics, start, end):
    """Select actual column labels, including both ends and single-day ranges."""
    selected = pd.MultiIndex.from_product([metrics, countries], names=data.index.names)
    return data.reindex(selected).loc[:, start:end].dropna(how="all")


def country_ranking(data, metric, day, limit):
    """Compare cumulative values on one reporting date across all locations."""
    return data.loc[metric, day].dropna().nlargest(limit).rename("Count").reset_index()
