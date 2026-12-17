from dataclasses import asdict as AsDictionary
import json as JsonCodec
import sys as System
from pathlib import Path as FilePath

from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.Native import DecodeNative


# process isolation exercises the native reader independently of fixture construction
def ParseRoster() -> None:
    Model = DecodeNative(
        FilePath("Keywords.xml").read_bytes(),
        FilePath("Resolved.bin").read_bytes(),
        Display=LinearDisplay(System.argv[1] if len(System.argv) > 1 else "in", 2),
    )
    Report: dict[str, object] = {
        "features": [
            {
                "id": Feature.object_id,
                "dimensions": [
                    AsDictionary(Dimension) for Dimension in Feature.dimensions
                ],
            }
            for Feature in Model.features
        ],
        "scalars": [AsDictionary(Scalar) for Scalar in Model.scalars],
        "diagnostics": list(Model.diagnostics),
    }
    _ = System.stdout.write(JsonCodec.dumps(Report))


if __name__ == "__main__":
    ParseRoster()
