from datetime import datetime

import pandas as pd

from utils.graph_data_extract import graph_data_extract


def stat_data_extract(threshold, online=False):
    """Compute counts and shares on the last date reported by all series."""
    confirmed, recovered, deaths = graph_data_extract(online=online)
    date = confirmed.columns[-1]
    df = pd.DataFrame(
        {
            "total_case": confirmed[date],
            "ac_recover": recovered[date],
            "ac_death": deaths[date],
        }
    )
    df["ac_active"] = df.total_case - df.ac_recover - df.ac_death

    total = df.total_case.replace(0, float("nan"))
    for metric in ("recover", "active", "death"):
        df[f"c_{metric}"] = df[f"ac_{metric}"] / total
    for metric in ("recover", "active", "death"):
        values = df[f"ac_{metric}"]
        df[f"w_{metric}"] = values / values.sum()
    df["Date"] = datetime.strptime(date, "%m/%d/%y").strftime("%d %b %Y")

    return df[df.total_case > threshold] if threshold else df
