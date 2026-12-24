# Security and dependency maintenance

## Running the examples

- Compose publishes services on IPv4 loopback. The containers run as an unprivileged user with Linux capabilities dropped. The dashboard containers have read-only root filesystems and use temporary storage.
- Jupyter uses its [default token authentication](https://jupyter-server.readthedocs.io/en/latest/operators/security.html). Anyone with access to a running notebook can execute code. Keep tokens, server logs and personal data out of issues and commits.
- The dashboards use fixed local data files. The call dashboard discards addresses before caching and exporting. Keep real call histories outside this repository. The scholarship PDF includes student records, so share aggregate results only.
- Refreshes are explicit. The optional data helpers use bounded HTTPS downloads and reject unexpected HTTP responses. Review new data before making it the dashboard input. Do not run untrusted notebooks or expose these development servers directly to the internet.

## Review dependencies

Both lock files contain direct and transitive packages with exact versions and SHA-256 hashes. Each app references the shared dashboard lock. Edit [requirements.in](requirements.in) or [Streamlit/requirements.in](Streamlit/requirements.in) to change direct dependencies.

With [uv](https://docs.astral.sh/uv/) installed, run the following commands from the repository root. Use a fresh virtual environment to check the install.

```sh
make lock
python -m pip install --require-hashes -r requirements.txt
python -m pip check
make audit PIP_AUDIT="uvx pip-audit"
```

Review both diffs, start the three apps, exercise their filters and rerun the notebooks on copies before accepting upgrades. The dashboard lock is constrained by the full environment. Regenerate both together. The [scheduled audit](.github/workflows/audit.yml) checks the pinned packages on Linux with Python 3.13 every Monday and can be run manually. It exits with a failure if an advisory is found. Dependabot checks Docker and GitHub Actions versions weekly.

## Outstanding dependency advisory

As of 24 December 2026, [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects Pillow through 13.0.0, the version required transitively in both environments. The advisory lists no patched release. The affected operation involves ImageMath integer division or modulo on crafted image data. The examples do not use ImageMath or accept uploaded images. Avoid adding untrusted image processing, and regenerate both locks when a fixed release becomes available. The audit reports this advisory without an exclusion.

## Reporting a problem

Use the repository's private vulnerability reporting option if available, or contact the maintainer privately. Include the affected revision, component and steps to reproduce. Remove credentials and personal data from logs and screenshots.
