# Security and dependency maintenance

## Running the examples

- Compose publishes services on IPv4 loopback. The containers run as an unprivileged user with Linux capabilities dropped. The dashboard containers have read-only root filesystems and use temporary storage.
- Jupyter uses its [default token authentication](https://jupyter-server.readthedocs.io/en/latest/operators/security.html). Anyone with access to a running notebook can execute code. Keep tokens, server logs and personal data out of issues and commits.
- The dashboards use fixed local data files. The call dashboard discards addresses before caching and exporting. Keep real call histories outside this repository. The scholarship PDF includes student records, so share aggregate results only.
- Refreshes are explicit. The optional data helpers use bounded HTTPS downloads and reject unexpected HTTP responses. Review new data before making it the dashboard input. Do not run untrusted notebooks or expose these development servers directly to the internet.

## Pillow security backport

As of 24 December 2026, [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects Pillow through 13.0.0. Certain integer operations in ImageMath can terminate the Python process. The maintainers [merged a fix](https://github.com/python-pillow/Pillow/pull/10641) and the advisory lists no fixed PyPI release.

Use the [Docker build or Python installer](README.md#python-setup) to get **13.0.0+pdv.1**. Both use the stable 13.0.0 [source archive](security/source.txt) and [locked build dependencies](security/build.txt). The [builder](security/build_pillow.py) verifies SHA-256 hashes, applies only the [native code change](security/CVE-2026-137940.patch) from [Pillow commit f1d7ae1](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08) and checks the resulting source digest before compiling. The patch is covered by the [Pillow license](security/Pillow.LICENSE).

Rebuild existing images with `docker compose up -d --build` or run `python security/install.py` in your project environment. Save edits from a running Jupyter container first. To verify a local install, run `python security/verify_pillow.py`. The check compares the installed package and native core versions, then verifies the loaded ImageMath extension against the SHA-256 digest in the installed wheel's `RECORD`.

**Requirements-only installations still use the affected PyPI release.** The application locks preserve the published version and hashes for upstream tracking. A hosted deployment that only reads those locks, including a Streamlit deployment without a custom build step, does not receive the patch. Avoid processing untrusted images. The examples use bundled data and do not accept image uploads.

## Review dependencies

The full and dashboard locks pin direct and transitive packages with SHA-256 hashes. Edit [requirements.in](requirements.in), [Streamlit/requirements.in](Streamlit/requirements.in) or [security/build.in](security/build.in) to change direct dependencies. The dashboard lock is constrained by the full environment.

With [uv](https://docs.astral.sh/uv/) and the [build prerequisites](README.md#python-setup) installed, run these commands from the repository root in a fresh, activated virtual environment.

```sh
make lock
python security/install.py
make audit
```

Review the lock diffs, exercise the dashboard filters and rerun the notebooks on copies before accepting upgrades. The [audit workflow](.github/workflows/audit.yml) builds the backport and checks the locks on Linux with Python 3.13 every Monday or on manual dispatch. Dependabot checks Docker and GitHub Actions versions weekly.

- `make audit-raw` runs strict `pip-audit` on the application, build and source locks. It currently reports the upstream Pillow advisory and exits nonzero.
- `make audit` checks the same report and the installed backport. It recognizes only CVE-2026-137940 on Pillow 13.0.0 with no listed fix. Other findings, a missing or mismatched backport, skipped packages, missing unconditional pins or a listed fixed version fail the check.

When a fixed release is published, confirm it contains the fix, regenerate both application locks, and remove the backport, its build steps and the advisory classification together. Restore direct hash-checked installs, rebuild the images and require a clean raw audit of both application locks.

## Reporting a problem

Use the repository's private vulnerability reporting option if available, or contact the maintainer privately. Include the affected revision, component and steps to reproduce. Remove credentials and personal data from logs and screenshots.
