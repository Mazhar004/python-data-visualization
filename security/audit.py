"""Audit upstream versions and classify the single, locally backported advisory."""

import json
import sys
from pathlib import Path

from verify_pillow import UPSTREAM, VERSION, check_lock, verify_install

ADVISORY = "CVE-2026-137940"


def main() -> None:
    check_lock(Path("requirements.txt"))
    check_lock(Path("Streamlit/requirements.txt"))
    # Empty, incomplete or invalid scanner output must never pass the audit.
    report = json.load(sys.stdin)
    packages = report["dependencies"]
    # Environment markers can legitimately omit packages on the current host.
    required = {
        line.split()[0]
        for lock in sys.argv[1:]
        for line in Path(lock).read_text().splitlines()
        if line and line[0].isalnum() and "==" in line and ";" not in line
    }
    scanned = {f"{pkg['name']}=={pkg.get('version')}" for pkg in packages}
    if not required or required - scanned:
        raise SystemExit(
            f"Incomplete pip-audit report. Missing {sorted(required - scanned)}"
        )
    try:
        verify_install()
    except (ImportError, OSError) as error:
        raise SystemExit(
            f"Could not verify the {ADVISORY} backport. {error}"
        ) from error
    unresolved = 0
    for pkg in packages:
        name, release = pkg["name"], pkg.get("version")
        if "skip_reason" in pkg:
            raise SystemExit(f"Could not audit {name}. {pkg['skip_reason']}")
        for advisory in pkg["vulns"]:
            identifier = advisory["id"]
            fixes = advisory["fix_versions"]
            if (
                name == "pillow"
                and release == UPSTREAM
                and identifier == ADVISORY
                and not fixes
            ):
                print(
                    f"{identifier} affects Pillow {release}. Upstream fix backported in {VERSION}."
                )
                continue
            unresolved += 1
            print(
                f"{name} {release} {identifier} — fixed releases {', '.join(fixes) or 'none listed'}"
            )
    if unresolved:
        raise SystemExit(f"{unresolved} unresolved advisory findings.")
    print(f"Audited {len(packages)} locked packages. No unresolved advisory findings.")


if __name__ == "__main__":
    main()
