# Bangladesh deposit rates

Compare historical annual deposit rates at **60 banks** from **January 2013 through June 2023**. The [bundled CSV](data/Processed_11%20Aug%202023.csv) comes from [Bangladesh Bank's monthly reports](https://www.bb.org.bd/en/index.php/financialactivity/interestdeposit). The filename records when the snapshot was prepared. The last report is for June.

[Hosted demo](https://bdbankanalysis.streamlit.app/) · [All dashboards](../README.md)

## Run locally

From the repository root, activate your [Python environment](../../README.md) and run the following commands.

```bash
python -m pip install --require-hashes -r Streamlit/BangladeshBankDeposit/requirements.txt
python -m streamlit run Streamlit/BangladeshBankDeposit/app.py --server.address=127.0.0.1 --server.port=8503
```

Open [the local dashboard](http://127.0.0.1:8503/). The app reads the snapshot locally. Its requirements file references the [shared dashboard dependencies](../requirements.txt), so keep the directory structure intact.

## Compare rates

1. Start with **Banks** to compare Agrani, BRAC and Sonali for fixed deposits of three to under six months. Add or remove banks to update all four metrics and the chart.
2. Switch to **Terms at one bank** to compare durations for a single bank. **Special notice deposit (SND)** offers five amount bands in Bangladeshi taka. **Savings deposit** has one rate per bank and month.
3. Move either end of **Reporting months** to narrow the inclusive period. Hover over a month for exact percentages. Use the legend to hide or show lines.
4. Open **View reported rates** or choose **Download filtered rates (CSV)**. The table, metrics and export include every reported rate matching the filters, including lines hidden with the legend.

Each observation represents one bank, month and term or amount. Published ranges are represented by their midpoints. The median gives each observation equal weight. Missing observations leave gaps and contribute nothing to the summary or download. The dashboard keeps the bank codes distinct and excludes category headings. The CSV includes both codes and display names, including [Midland Bank (MDBL)](https://www.bb.org.bd/pub/monthly/ibfs/ibfs_dec2023.pdf#page=9) and Mercantile Bank (MERCANTILE).

The source snapshot contains unusual values, including a 92.5% observation for MUTUAL TRUST in October 2014. Check outliers against the source before interpreting them. These historical figures do not describe current offers.

## Optional data refresh

Run the scraper separately if you need a newer dataset.

```bash
python Streamlit/BangladeshBankDeposit/data_scrap.py
```

The script requests each month from January 2013 through the current month. It checks the report headers, month and values and writes dated original and processed CSV files in this project's `data/` folder. Network failures, a changed table format or a browser challenge can interrupt the refresh. Inspect errors before retrying. Review the output before changing `DATA_PATH` in [app.py](app.py) and restarting the dashboard. A refresh leaves the bundled snapshot selected.

The [exploratory notebook](notebook/bb_bank_deposit_rate.ipynb) shows the underlying two-level CSV headers.
