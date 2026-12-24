# COVID-19 reports

The dashboard reads a [local CSV](../../CoronaAffectedCountry/Plotly/data/full_stats.csv) derived from the [Johns Hopkins CSSE archive](https://github.com/CSSEGISandData/COVID-19). The snapshot contains 201 reporting locations and runs from 22 January 2020 through 9 March 2023. Locations include territories and special reporting groups.

[Hosted demo](https://visualcovid.streamlit.app/) · [All dashboards](../README.md)

## Run locally

From the repository root, activate your [Python environment](../../README.md#python-setup) and run the following commands.

```sh
python -m pip install --require-hashes -r Streamlit/CovidDataAnalysis/requirements.txt
python -m streamlit run Streamlit/CovidDataAnalysis/app.py --server.address=127.0.0.1 --server.port=8502
```

Open [the local dashboard](http://127.0.0.1:8502/). Keep the repository structure intact so the dashboard can find the data.

## Read the charts

- **Compare locations** starts with confirmed cases for Bangladesh and Pakistan. Choose up to six locations, select one or more measures and drag either end of the date range. Both endpoints count. A single-day selection produces individual points.
- **Global ranking** compares all reporting locations on a single date. Choose the measure and the number of results, from 5 to 30. The ranking is independent of the filters in the comparison tab.
- Hover for counts, select a legend entry to toggle a series or open the data table below the chart. Each tab exports its own selection as CSV. Legend visibility only affects the chart.

The figures show cumulative reports. Narrowing a time range preserves the totals from earlier dates. The final nonzero global recovery report is **4 August 2021**. The dashboard treats subsequent recovery placeholders as unavailable, leaves the cells blank in mixed-date exports and limits the recovery ranking to that date.
