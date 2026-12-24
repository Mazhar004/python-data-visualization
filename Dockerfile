FROM python:3.13-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
RUN useradd --create-home --uid 10001 analyst
WORKDIR /app

# Backport the upstream ImageMath fix until Pillow publishes a patched wheel.
FROM base AS pillow-builder
RUN apt-get update && apt-get install -y --no-install-recommends \
    g++ patch libjpeg62-turbo-dev libfreetype6-dev zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*
COPY security/build.txt security/
RUN pip install --no-cache-dir --require-hashes -r security/build.txt

COPY security/source.txt security/CVE-2026-137940.patch security/build_pillow.py security/verify_pillow.py security/
RUN --mount=type=cache,target=/root/.cache/pip python security/build_pillow.py /wheels

# Keep the original wheel and the compiler out of the final image layers.
FROM base AS notebook-packages
COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
RUN --mount=type=bind,from=pillow-builder,source=/wheels,target=/wheels \
    grep -q '^pillow==13\.0\.0 ' requirements.txt && \
    pip install --no-index --no-deps /wheels/pillow-*.whl && pip check

FROM base AS dashboard-packages
COPY Streamlit/requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
RUN --mount=type=bind,from=pillow-builder,source=/wheels,target=/wheels \
    grep -q '^pillow==13\.0\.0 ' requirements.txt && \
    pip install --no-index --no-deps /wheels/pillow-*.whl && pip check

FROM base AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg62-turbo libfreetype6 && rm -rf /var/lib/apt/lists/*

FROM runtime AS notebooks
COPY --from=notebook-packages /usr/local/ /usr/local/
RUN --mount=type=bind,source=security/verify_pillow.py,target=/tmp/verify_pillow.py python /tmp/verify_pillow.py
RUN chown analyst:analyst /app
COPY --chown=analyst:analyst . .
USER analyst
EXPOSE 8888
CMD ["jupyter", "notebook", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--KernelManager.transport_encryption=required"]

FROM runtime AS dashboards
COPY --from=dashboard-packages /usr/local/ /usr/local/
RUN --mount=type=bind,source=security/verify_pillow.py,target=/tmp/verify_pillow.py python /tmp/verify_pillow.py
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
