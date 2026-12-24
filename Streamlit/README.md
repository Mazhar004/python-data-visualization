# Streamlit dashboards

The three dashboards run independently on bundled CSV files. Each opens with a populated chart and supports interactive filters, exact values in a table and a filtered CSV download.

| Dashboard and guide | Data | Open locally | Hosted demo |
| --- | --- | --- | --- |
| [Call log analysis](CallLogAnalysis/) | 1,749 synthetic records for 47 contacts | [8501](http://127.0.0.1:8501/) | [calllog](https://calllog.streamlit.app/) |
| [COVID-19 reports](CovidDataAnalysis/) | 201 reporting locations, January 2020 to March 2023 | [8502](http://127.0.0.1:8502/) | [visualcovid](https://visualcovid.streamlit.app/) |
| [Bangladesh deposit rates](BangladeshBankDeposit/) | 60 banks, January 2013 to June 2023 | [8503](http://127.0.0.1:8503/) | [bdbankanalysis](https://bdbankanalysis.streamlit.app/) |

Hosted demos may be asleep or run a different revision. Use Docker or the installer below for a build that includes the [Pillow security fix](../SECURITY.md#pillow-security-backport).

## Launch without Docker

From the repository root, [create a virtual environment](../README.md#python-setup). Install the shared dependencies once and run each app in a separate terminal with the environment activated.

```sh
python security/install.py --dashboards
python -m streamlit run Streamlit/CallLogAnalysis/app.py --server.address=127.0.0.1 --server.port=8501
python -m streamlit run Streamlit/CovidDataAnalysis/app.py --server.address=127.0.0.1 --server.port=8502
python -m streamlit run Streamlit/BangladeshBankDeposit/app.py --server.address=127.0.0.1 --server.port=8503
```

Press Ctrl+C in each terminal to stop the servers. The per-app requirements files point to the shared lock. A host that only installs those files will get the original Pillow release. Use the Docker image or run the installer as part of the deployment build.

## Launch with Docker

Run `make apps` from the repository root. Use `make status` to see health checks and `make down` to stop the services. The [Docker guide](../README.md#docker-setup) covers rebuilding after edits and accessing Jupyter.
