# Python Data Visualization

Explore **three Streamlit dashboards and 17 Jupyter notebooks** with Plotly, Matplotlib and pandas. The projects use local datasets, so you can explore them without calling external data services.

[Project gallery](https://mazhar004.github.io/python-data-visualization/) · [Dashboard guide](Streamlit/) · [Security and updates](SECURITY.md)

Try the [interactive 3D rose](https://mazhar004.github.io/python-data-visualization/#playground) in the gallery. Rotate the flower, switch to a top view and move **Bloom** from 0.5× to 1.1× to see the petals open. The [Plotly notebook](Matplot2D3D/Rose%20in%203D.ipynb) shows how a single surface creates the flower.

## Pick a dashboard

| Project | Try this | Snapshot | Local address |
| --- | --- | --- | --- |
| [Call log analysis](Streamlit/CallLogAnalysis/) | Compare answered minutes by direction, then drill into a contact | 1,749 synthetic calls, 47 contacts | [8501](http://127.0.0.1:8501/) |
| [COVID-19 reports](Streamlit/CovidDataAnalysis/) | Compare location trends or rank cumulative reports on one date | 201 locations, January 2020 to March 2023 | [8502](http://127.0.0.1:8502/) |
| [Bangladesh deposit rates](Streamlit/BangladeshBankDeposit/) | Compare banks or switch to terms at one bank | 60 banks, January 2013 to June 2023 | [8503](http://127.0.0.1:8503/) |

Each app opens with a chart. Change the controls to update the data, inspect exact values in a table or download a filtered CSV. The COVID and bank snapshots are historical. Recovery reporting ends on 4 August 2021. The [dashboard guide](Streamlit/) includes hosted demo links, which can run a different revision.

## Docker setup

Docker Compose is the simplest way to get the [Pillow security fix](SECURITY.md#pillow-security-backport), including on Windows. The first build compiles Pillow from verified source. Run this command from the repository root to build and start the dashboards.

```sh
docker compose up -d --build call-log-analysis covid-data-analysis bank-deposit-analysis
```

Open one of the local addresses above. Run `docker compose ps` for service health. After changing code or data, repeat the build command.

To include Jupyter, run the following commands.

```sh
docker compose up -d --build jupyter
docker compose exec jupyter jupyter server list
```

Open [Jupyter on port 8888](http://127.0.0.1:8888/) and paste the generated token into the login form. Keep the token private. The container works on a copy of the repository. **Download edited notebooks before removing or rebuilding the container.** For edits directly in your checkout, use the Python setup.

Use `docker compose down` to stop and remove the containers. With Make installed, `make up-build` starts all four services, `make apps` starts the dashboards, `make jupyter` starts the notebook service and `make down` stops the stack.

## Python setup

Use Python 3.13 to match Docker. The dependency locks target Python 3.12 and newer. The installer builds a patched Pillow wheel, installs the locked packages and checks the result. **Installing the requirements files alone skips the fix.**

For a native build, install Python headers and venv support, a C/C++ compiler, `patch`, and the JPEG, zlib and FreeType development libraries. On Debian or Ubuntu, the native build packages include `g++ patch libjpeg-dev zlib1g-dev libfreetype6-dev`. On macOS, use Xcode Command Line Tools and install `jpeg-turbo` and `freetype` with Homebrew. See [Pillow's build guide](https://pillow.readthedocs.io/en/stable/installation/building-from-source.html) for platform details.

Run these commands from the repository root.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python security/install.py
```

For the dashboards alone, use `python security/install.py --dashboards` in the activated environment. If you already have a checkout, rerun the installer or rebuild the Docker images to pick up the patch.

To start an app, use its path and port from the [dashboard guide](Streamlit/). For example, run the following command to open the call log.

```sh
python -m streamlit run Streamlit/CallLogAnalysis/app.py --server.address=127.0.0.1 --server.port=8501
```

## Explore the notebooks

Run `jupyter notebook --KernelManager.transport_encryption=required` from the repository root to require encrypted kernel connections. Open a notebook in its own project folder and run the cells in order. Review notebook code before executing it. A few examples save output files alongside the notebook.

| Project | What you can explore |
| --- | --- |
| [COVID-19 with Matplotlib](CoronaAffectedCountry/MatPlot/) | Country comparisons, word clouds and aggregate counts |
| [COVID-19 with Plotly](CoronaAffectedCountry/Plotly/) | Interactive rankings and historical time series |
| [SSC scholarships](SSCScholarship/) | Extract 2022 Dinajpur school results from a PDF using pypdf |
| [KUET enrollment](KuetStudentGenderRatio/) | Compare 15 departments using the 2019 enrollment snapshot |
| [3D rose](Matplot2D3D/#3d-rose) | Change the bloom, petal color and camera angle, then export a PNG |
| [Mathematical art](Matplot2D3D/) | Heart curves, prime numbers, 3D distributions and sine waves |
| [Geometric shapes](GeometricShape/) | Draw shapes as text and plots |
| [Progress bar](ProgressBar/) | Animate a percentage in Jupyter or the terminal |
| [Call notebooks](Streamlit/CallLogAnalysis/notebook/) | Generate synthetic calls and analyze the included sample |
| [Deposit notebook](Streamlit/BangladeshBankDeposit/notebook/) | Explore the monthly deposit table and rate categories |

## Preview the gallery

Run `make gallery` or use Python alone. The preview generator uses the standard library to build three charts from the CSVs and copy eight example images into `docs/previews/`.

```sh
python3 scripts/gallery.py
python3 -m http.server 8095 --bind 127.0.0.1 --directory docs
```

Open [the local gallery](http://127.0.0.1:8095/). Drag the rose or focus it and use the arrow keys. Choose **2D curves** to adjust the curve family and frequency. Both explorers run entirely in the browser. Combine category filters with search and share the resulting address. Select a chart to enlarge it and press Escape to close the preview.

The [Pages workflow](.github/workflows/pages.yml) generates the same assets on pushes to `main` and publishes only `docs/`. Enable GitHub Actions as the Pages source when deploying a fork. The hosted gallery updates after deployment.
