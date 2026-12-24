from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PartTextProbe import PROPERTY_DIAGNOSTIC, PROPERTY_STATUS, check_model, read_part
from convert.adapters.solidworks.Container.Archive import EncodeClass
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive

MANAGER = "Contents/CusProps"
DIAGNOSTIC = "part properties require an empty compatible native manager"


def check(directory):
    receipt = json.loads((directory / "receipt.json").read_bytes())
    measurements = (directory / "measurements.json").read_bytes()
    if sha256(measurements).hexdigest() != receipt["measurement_receipt_sha256"]:
        raise ValueError("native measurement pin differs")
    native = json.loads(measurements)["observations"]["reopened_files"]
    good = []
    bad = []
    for row in receipt["native_files"]:
        name = row["file"]
        if native[name]["open_status"] != {"errors": 0, "warnings": 0}:
            raise ValueError("native archive did not reopen cleanly")
        raw = (directory / name).read_bytes()
        if sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError("native archive pin differs")
        doc = read_part(raw)
        config, = doc.configurations
        assert doc.metadata[PROPERTY_STATUS]["status"] == "complete"
        assert not any(d.code == PROPERTY_DIAGNOSTIC for d in doc.diagnostics)
        assert not doc.metadata.get("custom_properties")
        assert not config.attributes.get("custom_properties")
        assert doc.metadata["solidworks.empty_configuration_property_owner"] == {
            "configuration_id": config.id, "native_configuration_id": 0, "name": native[name]["configuration"],
        }
        assert "solidworks.summary_save_provenance" in doc.metadata
        good.append(name)
        if name != "P02-solidworks-baseline-a.SLDPRT":
            continue
        streams = dict(SldprtArchive.from_bytes(raw).streams)
        data = streams[MANAGER]
        tag = EncodeClass("moFilePropContainer_c", 1)
        assert data[-1] == 0 and data.count(tag) == 1
        controls = {
            "manager policy": data[:-1] + b"\x01",
            "trailing data": data + b"\x00",
            "wrong file owner": data.replace(tag, EncodeClass("moCutListPropContainer_c", 1)),
        }
        for label, manager in controls.items():
            streams[MANAGER] = manager
            changed = read_part(BuildSldprt(streams, Template=raw))
            check_model(doc, changed)
            assert changed.metadata[PROPERTY_STATUS]["status"] == "unsupported"
            assert any(row.code == PROPERTY_DIAGNOSTIC for row in changed.diagnostics)
            assert "solidworks.empty_configuration_property_owner" not in changed.metadata
            bad.append(label)
    return {"read": sorted(good), "refused": sorted(bad)}


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), sort_keys=True))
