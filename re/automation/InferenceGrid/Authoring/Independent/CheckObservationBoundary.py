# SPDX-License-Identifier: MIT

"""Exercise both observation input routes with synthetic files outside the checkout."""

from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def exercise(root):
    assembler = Path(__file__).resolve().with_name("AssemblePinObservations.py")
    source = root / "input.bin"
    roster = root / "roster.json"
    limit = 256 * 1024 * 1024
    for size in (limit, limit + 1):
        with source.open("wb") as stream:
            stream.truncate(size)
        if source.stat().st_size != size:
            raise RuntimeError("incorrect fixture size")
        pair = [str(source), digest(source)]
        roster.write_bytes(json.dumps([pair]).encode("utf-8"))
        for option, values in (("--pin", pair), ("--pin-manifest", [str(roster), digest(roster)])):
            output = root / f"{option}-{size}.json"
            result = subprocess.run(
                [sys.executable, "-IB", str(assembler), option, *values, "--output", str(output)],
                cwd=root, capture_output=True, text=True, timeout=180,
            )
            if size == limit:
                if result.returncode or json.loads(output.read_bytes()) != dict([pair]):
                    raise RuntimeError(f"{option} refused the exact limit or published incorrect observations: {result.stderr}")
            elif result.returncode != 2 or "input exceeds 256 MiB" not in result.stderr or output.exists():
                raise RuntimeError(f"{option} failed to refuse the oversized file cleanly: {result.stderr}")
            print(f"{option} {size} bytes passed with exit {result.returncode}")


if __name__ == "__main__":
    if sys.platform != "win32" or sys.version_info < (3, 14):
        raise SystemExit("use Windows Python 3.14 or newer")
    with tempfile.TemporaryDirectory(prefix="ObservationBoundary-") as directory:
        exercise(Path(directory).resolve(strict=True))
