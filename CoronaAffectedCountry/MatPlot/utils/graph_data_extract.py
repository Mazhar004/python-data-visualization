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
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def graph_data_extract(online=False):
    """Read the snapshots, or load the JHU archive without overwriting them."""
    all_data = []
    for category, url in DATA_URLS.items():
        if online:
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
            df = df.drop(columns=["Lat", "Long", "Province/State"])
            df = df.apply(pd.to_numeric).groupby(level=0).sum()
        else:
            df = pd.read_csv(DATA_DIR / f"{category}.csv", index_col="Country/Region")
            df = df.apply(pd.to_numeric)

        all_data.append(df)

    # After recovery reporting ended the archive uses zeros. Restrict all
    # series to the same reporting window for the active-case calculation.
    last_recovery = all_data[1].ne(0).any(axis=0)
    last_date = last_recovery.index[last_recovery][-1]
    return [df.loc[:, :last_date] for df in all_data]
