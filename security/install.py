"""Install the verified Pillow backport before resolving the project's locked packages."""

import argparse
import sys
import venv
from pathlib import Path
from tempfile import TemporaryDirectory

from build_pillow import HERE, run
from verify_pillow import check_lock

ROOT = HERE.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--dashboards", action="store_true", help="Skip notebook packages"
    )
    group.add_argument(
        "--pillow-only", action="store_true", help="Build and install only the backport"
    )
    args = parser.parse_args()
    if sys.prefix == sys.base_prefix:
        parser.error(
            "Activate a project virtual environment first, or use Docker Compose."
        )

    lock = (ROOT / "Streamlit" if args.dashboards else ROOT) / "requirements.txt"
    check_lock(lock)
    with TemporaryDirectory() as tmp:
        builder = Path(tmp) / "builder"
        wheels = Path(tmp) / "wheels"
        venv.create(builder, with_pip=True)
        python = builder / (
            "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
        )
        pip = [python, "-m", "pip", "--disable-pip-version-check"]
        run(*pip, "install", "--require-hashes", "-r", HERE / "build.txt")
        run(python, HERE / "build_pillow.py", wheels)
        (wheel,) = wheels.glob("pillow-*.whl")
        target = [*pip, "--python", sys.executable]
        run(*target, "install", "--force-reinstall", "--no-index", "--no-deps", wheel)
        if not args.pillow_only:
            # A local version satisfies the public ==13.0.0 pin (PEP 440).
            run(
                *target,
                "install",
                "--require-hashes",
                "-r",
                lock,
            )
        run(*target, "check")
        run(sys.executable, HERE / "verify_pillow.py")


if __name__ == "__main__":
    main()
