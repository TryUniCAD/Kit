from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PartTextProbe import PROPERTY_DIAGNOSTIC, PROPERTY_STATUS, check_model, read_part
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive


def check(directory):
    receipt = json.loads((directory / "receipt.json").read_bytes())
    raw = (directory / "measurements.json").read_bytes()
    assert sha256(raw).hexdigest() == receipt["measurement_receipt_sha256"]
    measured = json.loads(raw)
    assert measured["authoring_process_id"] != measured["reopen_process_id"]
    native = measured["observations"]["reopened_files"]
    good, refused = [], []
    for row in receipt["native_files"]:
        name = row["file"]
        assert native[name]["open_status"] == {"errors": 0, "warnings": 0}
        data = (directory / name).read_bytes()
        assert sha256(data).hexdigest() == row["sha256"]
        doc = read_part(data)
        config, = doc.configurations
        assert doc.metadata[PROPERTY_STATUS]["status"] == "complete"
        assert not any(d.code == PROPERTY_DIAGNOSTIC for d in doc.diagnostics)
        assert not doc.metadata["custom_properties"] and not config.attributes["custom_properties"]
        assert doc.metadata["solidworks.empty_configuration_property_owner"] == {
            "configuration_id": config.id, "native_configuration_id": 0, "name": native[name]["configuration"],
        }
        good.append(name)
        if name != "P04-solidworks-baseline-a.SLDPRT":
            continue
        streams = SldprtArchive.from_bytes(data).streams
        for key in ("Contents/CusProps", "Contents/Config-0", "Contents/Config-0-ResolvedFeatures"):
            altered = dict(streams)
            altered[key] += bytes(1)
            changed = read_part(BuildSldprt(altered, Template=data))
            if key == "Contents/CusProps":
                check_model(doc, changed)
            assert changed.metadata[PROPERTY_STATUS]["status"] == "unsupported"
            assert any(row.code == PROPERTY_DIAGNOSTIC for row in changed.diagnostics)
            assert "solidworks.empty_configuration_property_owner" not in changed.metadata
            refused.append(key)
    assert sorted(good) == sorted(native)
    return {"read": len(good), "refused": refused}


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]))))
