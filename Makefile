.PHONY: build up up-build down logs restart clean jupyter apps status gallery lock audit

PYTHON ?= python3
PIP_AUDIT ?= pip-audit
COMPILE = uv pip compile --upgrade --python-version 3.12 --universal --generate-hashes --no-annotate

# Build all Docker images
build:
	docker compose build

# Start all services
up:
	docker compose up -d

# Start all services with build
up-build:
	docker compose up -d --build

# Stop all services
down:
	docker compose down

# View logs for all services
logs:
	docker compose logs -f

# View logs for a specific service
logs-%:
	docker compose logs -f $*

# Restart all services
restart:
	docker compose restart

# Remove all containers, images, and volumes
clean:
	docker compose down --rmi all --volumes --remove-orphans

# Run only the Jupyter notebook server
jupyter:
	docker compose up -d jupyter

# Run only the Streamlit apps
apps:
	docker compose up -d call-log-analysis covid-data-analysis bank-deposit-analysis

# Check service health
status:
	docker compose ps

# Build repository-local previews, then serve just the public files.
gallery:
	$(PYTHON) scripts/gallery.py
	$(PYTHON) -m http.server 8095 --bind 127.0.0.1 --directory docs

# Resolve the dashboard subset against the same versions as the full environment.
lock:
	$(COMPILE) requirements.in -o requirements.txt
	$(COMPILE) -c requirements.txt Streamlit/requirements.in -o Streamlit/requirements.txt

# Both lock files contain all transitive pins. No package installation is needed.
audit:
	$(PIP_AUDIT) --require-hashes --disable-pip -r requirements.txt -r Streamlit/requirements.txt
