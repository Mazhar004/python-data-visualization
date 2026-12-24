"""Check the lock and the installed native extension before trusting the backport."""

import base64
import hashlib
from importlib.metadata import distribution
from pathlib import Path

UPSTREAM = "13.0.0"
VERSION = f"{UPSTREAM}+pdv.1"


def check_lock(lock: Path) -> None:
    if not any(
        line.startswith(f"pillow=={UPSTREAM} ")
        for line in lock.read_text().splitlines()
    ):
        raise SystemExit(
            f"Pillow changed in {lock}. Review and retire the backport before upgrading."
        )


def verify_install() -> None:
    from PIL import _imaging, _imagingmath

    package = distribution("pillow")
    if package.version != VERSION or _imaging.PILLOW_VERSION != VERSION:
        raise SystemExit(
            f"Expected Pillow {VERSION}. Run security/install.py in your virtual environment."
        )

    # Match the actual loaded extension to its hash in the installed wheel's RECORD.
    binary = Path(_imagingmath.__file__).resolve()
    for entry in package.files or ():
        if entry.name == binary.name and entry.locate().resolve() == binary:
            digest = base64.urlsafe_b64encode(
                hashlib.sha256(binary.read_bytes()).digest()
            )
            if (
                entry.hash
                and entry.hash.mode == "sha256"
                and entry.hash.value == digest.rstrip(b"=").decode("ascii")
            ):
                return
            break
    raise SystemExit("Pillow ImageMath does not match the wheel's installation record.")


if __name__ == "__main__":
    verify_install()
