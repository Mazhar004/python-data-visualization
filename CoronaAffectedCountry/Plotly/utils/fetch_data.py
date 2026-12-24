from io import BytesIO
from pathlib import Path

import pandas as pd
import requests

MAX_CSV_BYTES = 8 * 1024 * 1024
BASE_URL = (
    "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/"
    "csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_"
)
DATA_URLS = {
    "Confirmed": f"{BASE_URL}confirmed_global.csv",
    "Recovered": f"{BASE_URL}recovered_global.csv",
    "Death": f"{BASE_URL}deaths_global.csv",
}
SNAPSHOT = Path(__file__).resolve().parents[1] / "data" / "full_stats.csv"


def get_data(online=False):
    """Load the snapshot, or query the JHU archive without modifying local files."""
    if not online:
        df = pd.read_csv(SNAPSHOT, index_col=["Dataset", "Country"])
        df.columns = pd.to_datetime(df.columns, format="%Y-%m-%d")
        return df

    frames = {}
    for category, url in DATA_URLS.items():
        with requests.get(
            url, timeout=(5, 30), allow_redirects=False, stream=True
        ) as response:
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError(
                    f"Unexpected response from the JHU archive: {response.status_code}"
                )
            csv = response.raw.read(MAX_CSV_BYTES + 1, decode_content=True)
            if len(csv) > MAX_CSV_BYTES:
                raise ValueError("The archive file exceeds 8 MiB")
        df = pd.read_csv(BytesIO(csv), index_col="Country/Region")
        df = df.drop(columns=["Province/State", "Lat", "Long"])
        df.columns = pd.to_datetime(df.columns, format="%m/%d/%y")
        frames[category] = df.apply(pd.to_numeric).groupby(level=0).sum()
    return pd.concat(frames, names=["Dataset", "Country"])
