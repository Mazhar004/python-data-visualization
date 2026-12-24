# Call log analysis

Compare incoming and outgoing calls, explore a contact’s history, or see when calls happen during the day. The [sample CSV](data/Artifical_Call_Log_Data.csv) contains 1,749 synthetic records for 47 contacts from 29 April 2022 through 8 January 2023. The names are labels for generated data. The app reads this file locally and never connects to a phone.

[Hosted demo](https://calllog.streamlit.app/) · [All dashboards](../README.md)

## Run locally

From the repository root, activate your [Python environment](../../README.md) and run the following commands.

```sh
python -m pip install --require-hashes -r Streamlit/CallLogAnalysis/requirements.txt
python -m streamlit run Streamlit/CallLogAnalysis/app.py --server.address=127.0.0.1 --server.port=8501
```

Open [the dashboard](http://127.0.0.1:8501). The app's requirements file references the [shared dashboard dependencies](../requirements.txt), so keep the directory structure intact.

## Explore the sample

1. Start with **Talk time by direction**. The initial view shows the ten contacts with the most answered minutes. Change **Top contacts** to see more or fewer people. Both directions stay together for each contact.
2. Use **Date range**, **Contacts** and **Direction** to narrow the data. Both endpoints count. An empty contact selection includes everyone.
3. Switch **Analysis** to **Answered calls by hour** for a 24-hour view, or **Contact details** for one person's counts, outcomes and talk time. The **Contact** selector also updates the metrics and export.
4. Open **Ranking data** to read exact chart values or **Filtered call records** to inspect the source rows. **Download filtered calls (CSV)** saves the selected records with dates, names, directions, statuses and durations in seconds. The app discards the address column before caching and export.

## How to read the numbers

- Each row counts as a call. The sample includes two repeated rows. The full selection contains 1,159 answered calls and 2,014.25 minutes of talk time.
- Talk time and average call length use answered calls only. With no answered calls, the average displays a dash. **Average call length** ranks contacts by their mean across all selected answered calls, then shows each direction separately.
- **Missed calls** and **Rejected incoming calls** refer to distinct incoming statuses. **Unanswered outgoing calls** counts calls with no answer, regardless of the reason.
- The summary and CSV include all statuses in the current selection. Changing the chart or ranking limit only changes the visualization. For example, selecting **Outgoing** with **Missed calls** leaves the chart empty while the metrics still describe the outgoing records.

The [data generator](notebook/Artificial%20Data%20Generate.ipynb) creates 1,750 reproducible synthetic records in `data/generated_call_log.csv`. It leaves the original sample intact. The [analysis notebook](notebook/Call%20Log%20Analysis.ipynb) and dashboard both use the 1,749-row sample.
