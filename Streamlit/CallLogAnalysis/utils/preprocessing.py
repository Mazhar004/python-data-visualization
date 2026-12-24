"""Prepare the synthetic call records for display and download."""

from pathlib import Path

import pandas as pd


def read_calls(path: Path) -> pd.DataFrame:
    """Keep saved contacts only and discard addresses before caching."""
    calls = pd.read_csv(path, dtype={"Name": str, "Address": str})
    saved = calls["Name"].notna() & calls["Name"].ne(calls["Address"])
    calls = calls.loc[saved, ["Date", "Name", "Direction", "Status", "Duration"]].copy()
    calls["Date"] = pd.to_datetime(calls["Date"], format="%m/%d/%Y (%I:%M:%S %p)")
    duration = pd.to_timedelta("00:" + calls.pop("Duration").fillna("00:00"))
    calls["Seconds"] = duration.dt.total_seconds().astype(int)
    return calls.sort_values("Date", ascending=False, ignore_index=True)
