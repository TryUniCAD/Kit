import json as JsonTools
import subprocess as ProcessTools
from pathlib import Path
from typing import cast

from ObjectMap import ObjectMap
from Approval.HasPlanProof import HasPlanProof


# full source qualification requires immutable delivery complete source access and the independent planning proof
def CheckCoverage(Context: dict[str, object]) -> None:
    if not HasPlanProof(Context):
        raise ValueError("Complete trusted planning proof is required")
    BundleData = ObjectMap(Context["bundle"])
    if "review_scope" in Context:
        ProcessTools.run(
            [
                "node",
                str(Path(__file__).with_name("Scoped") / "CheckScope.cjs"),
                str(BundleData["sha256"]),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
    if "review_scope" in Context:
        Manifest = ObjectMap(
            JsonTools.loads(Path("ReviewInput/Bundle/Manifest.json").read_text())
        )
        Entries = {
            str(ObjectMap(Entry)["id"]): ObjectMap(Entry)
            for Entry in cast(list[object], Manifest["entries"])
        }
        Blobs = ObjectMap(Manifest["blobs"])
        if ObjectMap(Context["review_scope"]).get("material_unqualified") or any(
            ObjectMap(Blobs[str(Entries[str(SourceId)]["oid"])]).get("text") is False
            for SourceId in cast(list[object], Manifest["required"])
        ):
            raise ValueError(
                "Required artifact semantics remain unqualified beyond raw byte delivery"
            )
    ProcessTools.run(
        [
            "node",
            str(Path(__file__).with_name("Validate.cjs")),
            "ReviewInput/Bundle/Manifest.json",
            "ReviewCoverage/Reads.jsonl",
            str(BundleData["sha256"]),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
