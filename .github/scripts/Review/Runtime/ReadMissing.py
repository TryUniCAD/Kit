import json as JsonTools
import hashlib as HashTools
import subprocess as ProcessTools
import time as TimeTools
from pathlib import Path


# trusted source receipts must identify unfinished work rather than relying on model assertions
def ReadMissing(Runtime: dict[str, object], Deadline: float) -> list[object]:
    Coverage = ProcessTools.run(
        [
            "node",
            str(Path(__file__).resolve().parents[1] / "Bundle/Validate.cjs"),
            "ReviewInput/Bundle/Manifest.json",
            "ReviewCoverage/Reads.jsonl",
            str(Runtime["bundle_sha256"]),
            "--missing",
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=max(0.001, Deadline - TimeTools.monotonic()),
    )
    CoverageData = JsonTools.loads(Coverage.stdout)
    Missing = CoverageData["missing"]
    if not isinstance(Missing, list):
        raise ValueError("Invalid trusted coverage response")
    Path("ReviewCoverage/Missing.json").write_text(
        JsonTools.dumps(
            {
                **CoverageData,
                "receipt_sha256": HashTools.sha256(
                    Path("ReviewCoverage/Reads.jsonl").read_bytes()
                ).hexdigest(),
            },
            indent=2,
        )
        + "\n"
    )
    return Missing
