"""Aggregations for the filtered call log."""

import pandas as pd

from utils.figconfig import Ranking


def rank_contacts(calls: pd.DataFrame, ranking: Ranking, limit: int) -> pd.DataFrame:
    """Rank contacts before splitting them so both directions stay together."""
    matching = calls.loc[calls["Status"] == ranking.status]
    keys = ["Name", "Direction"] if ranking.by_direction else ["Name"]

    def aggregate(columns: list[str]) -> pd.Series:
        grouped = matching.groupby(columns)["Seconds"]
        if ranking.unit == "Minutes":
            return grouped.sum() / 60
        if ranking.unit == "Seconds":
            return grouped.mean()
        return grouped.size()

    # The overall mean weights each call equally, even with unequal direction counts.
    order = aggregate(["Name"]).nlargest(limit).index
    values = aggregate(keys).rename(ranking.unit).reset_index()
    values = values[values["Name"].isin(order)]
    return values.sort_values("Name", key=lambda names: names.map(order.get_loc))


def direction_summary(calls: pd.DataFrame) -> pd.DataFrame:
    """Keep call counts separate from total and average answered duration."""
    answered = calls.loc[calls["Status"] == "Answered"].groupby("Direction")["Seconds"]
    return (
        pd.DataFrame(
            {
                "Calls": calls.groupby("Direction").size(),
                "Answered": answered.size(),
                "Talk time (min)": answered.sum() / 60,
                "Average (sec)": answered.mean(),
            }
        )
        .fillna({"Answered": 0, "Talk time (min)": 0})
        .round(2)
    )
