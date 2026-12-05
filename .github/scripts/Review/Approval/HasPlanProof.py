import subprocess as ProcessTools
from pathlib import Path
from typing import cast

from ObjectMap import ObjectMap


# scoped code approval must never bypass exact trusted planning reconstruction and complete changed input delivery
def HasPlanProof(Context: dict[str, object]) -> bool:
    if "bundle" not in Context:
        return not any(
            any(
                str(ObjectMap(Entry).get(Field, "")).startswith(
                    "Documentation/Planning/"
                )
                for Field in ("path", "previous_path")
            )
            for Entry in cast(list[object], Context["files"])
        )
    try:
        ProcessTools.run(
            [
                "node",
                str(Path(__file__).parents[1] / "Planning/CheckPlanning.cjs"),
                str(ObjectMap(Context["bundle"])["sha256"]),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (OSError, ValueError, ProcessTools.SubprocessError):
        return False
    return True
