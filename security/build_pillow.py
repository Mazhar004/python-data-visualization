"""Build Pillow 13.0.0 with the native fix from python-pillow/Pillow#10641."""

import hashlib
import shutil
import subprocess  # nosec B404
import sys
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

from verify_pillow import UPSTREAM, VERSION

HERE = Path(__file__).resolve().parent
# SHA-256 of the 13.0.0 file after applying only the native hunk from
# https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08
PATCHED_SOURCE = "d697d3af7939a965bd9d1d8778b4e5a65d9393cbaa9b74f8146e1f6a3de7d1dc"


def run(*args: str | Path, cwd: Path | None = None) -> None:
    """Run the builder's Python or system patch command without shell expansion."""
    if not Path(args[0]).is_absolute():
        raise ValueError("Build commands require an absolute executable path")
    subprocess.run(args, cwd=cwd, check=True, shell=False)  # noqa: S603  # nosec B603


def build(wheels: Path) -> None:
    patch = shutil.which("patch")
    if not patch:
        raise SystemExit("Install the patch utility or use Docker Compose.")
    pip = [sys.executable, "-m", "pip", "--disable-pip-version-check"]
    with TemporaryDirectory() as tmp:
        run(
            *pip,
            "download",
            "--no-deps",
            "--no-binary=:all:",
            "--no-build-isolation",
            "--require-hashes",
            "-r",
            HERE / "source.txt",
            "-d",
            tmp,
        )
        source = Path(tmp) / f"pillow-{UPSTREAM}"
        with tarfile.open(f"{source}.tar.gz") as archive:
            archive.extractall(tmp, filter="data")

        run(patch, "-p1", "-F0", "-i", HERE / "CVE-2026-137940.patch", cwd=source)
        native = source / "src/_imagingmath.c"
        if hashlib.sha256(native.read_bytes()).hexdigest() != PATCHED_SOURCE:
            raise RuntimeError("Unexpected Pillow source after applying the backport")
        version_file = source / "src/PIL/_version.py"
        version_file.write_text(
            version_file.read_text().replace(f'"{UPSTREAM}"', f'"{VERSION}"')
        )
        run(
            *pip,
            "wheel",
            "--no-deps",
            "--no-index",
            "--no-build-isolation",
            "-C",
            "freetype=enable",
            "-C",
            "parallel=4",
            "-w",
            wheels.resolve(),
            source,
        )
        if not list(wheels.glob(f"pillow-{VERSION}-*.whl")):
            raise RuntimeError("The wheel is missing its local version identifier")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
