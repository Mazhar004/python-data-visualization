FROM python:3.13-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
RUN useradd --create-home --uid 10001 analyst
WORKDIR /app

FROM base AS notebooks
COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
RUN chown analyst:analyst /app
COPY --chown=analyst:analyst . .
USER analyst
EXPOSE 8888
CMD ["jupyter", "notebook", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--KernelManager.transport_encryption=required"]

FROM base AS dashboards
COPY Streamlit/requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY .streamlit/config.toml .streamlit/
COPY Streamlit/CallLogAnalysis/app.py Streamlit/CallLogAnalysis/
COPY Streamlit/CallLogAnalysis/utils/ Streamlit/CallLogAnalysis/utils/
COPY Streamlit/CallLogAnalysis/data/ Streamlit/CallLogAnalysis/data/
COPY Streamlit/BangladeshBankDeposit/*.py Streamlit/BangladeshBankDeposit/
COPY Streamlit/BangladeshBankDeposit/data/ Streamlit/BangladeshBankDeposit/data/
COPY Streamlit/CovidDataAnalysis/*.py Streamlit/CovidDataAnalysis/
COPY CoronaAffectedCountry/Plotly/data/full_stats.csv CoronaAffectedCountry/Plotly/data/
USER analyst
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0 STREAMLIT_SERVER_HEADLESS=true
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"]
CMD ["streamlit", "run", "Streamlit/CallLogAnalysis/app.py"]
