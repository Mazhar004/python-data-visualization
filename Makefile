.PHONY: build up up-build down logs restart clean jupyter apps status gallery lock audit audit-raw

PYTHON ?= $(if $(VIRTUAL_ENV),python,$(if $(wildcard .venv/bin/python),.venv/bin/python,python3))
PIP_AUDIT ?= $(if $(shell command -v pip-audit),pip-audit,uvx pip-audit==2.10.1)
LOCKS = requirements.txt Streamlit/requirements.txt security/build.txt security/source.txt
AUDIT = $(PIP_AUDIT) --strict --require-hashes --disable-pip $(addprefix -r ,$(LOCKS))
COMPILE = uv pip compile --upgrade --python-version 3.12 --universal --generate-hashes --no-annotate

# Build all Docker images
build:
	docker compose build

# Rebuild changed layers so older images cannot bypass the backport.
up up-build:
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
	docker compose up -d --build jupyter

# Run only the Streamlit apps
apps:
	docker compose up -d --build call-log-analysis covid-data-analysis bank-deposit-analysis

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
	$(COMPILE) security/build.in -o security/build.txt

# Keep the scanner's complete upstream report available without any exceptions.
audit-raw:
	$(AUDIT)

# pip-audit returns 1 for findings. Only accept that exit with a complete report.
audit:
	@report=$$(mktemp) || exit 1; trap 'rm -f "$$report"' EXIT; \
	$(AUDIT) --format=json > "$$report" || [ $$? -eq 1 ] || exit 1; \
	$(PYTHON) security/audit.py $(LOCKS) < "$$report"
