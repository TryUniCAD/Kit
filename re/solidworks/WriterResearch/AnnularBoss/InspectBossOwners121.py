"""Independently read the configured extrusion owners with pinned #121."""

from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from InspectRegionOwners121 import pinned_reader


def record(node):
    return {"span": [node.StartOffset, node.EndOffset], "object": node.IndexValue}


def inspect(path):
    from convert.adapters.solidworks.Container.Container import SldprtArchive
    from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
    from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
    from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink

    data = path.read_bytes()
    link = ReadNativeLink(SldprtArchive.from_bytes(data), 0)
    for graph in (link.ConfigValue, link.ResolvedValue):
        evidence = graph.ReportValue
        if not evidence["completed"] or evidence["missing_schemas"] or evidence["provisional_schemas"]:
            raise ValueError("pinned typed model graph is incomplete")
    roots = tuple(node for node in link.ResolvedValue.RootsValue if node is not None)
    by_id = {NativeNodeId(node): node for node in roots
             if type(node.FieldsValue.get("f08")) is int and node.FieldsValue["f08"] >= 0}
    profile, = (node for node in roots if node.ClassValue.NameValue == "moProfileFeature_c")
    boss, = (node for node in roots if node.ClassValue.NameValue == "moExtrusion_c")
    extrusion = ReadExtrude(link, boss, by_id)
    if roots[-1] is not boss or extrusion.ProfileValue is not profile or extrusion.ParentsValue != (profile,):
        raise ValueError("terminal blind extrusion does not own its actual local profile")
    fields = boss.FieldsValue
    end = fields["f818"]
    driver = extrusion.RequireDepth()
    outputs = []
    for row in fields["f528"]["items"]:
        atom = row["o"]
        af = atom.FieldsValue
        if (atom.ClassValue.NameValue != "moAtom_c" or af["body_kind"] != 0
                or af["f12c"] != af["f130"] or af["f130"] != NativeNodeId(boss)):
            raise ValueError("output atom is not the attained solid producer")
        outputs.append({"object": atom.IndexValue, "body_id": af["f140"], "producer": af["f130"]})
    if [row["body_id"] for row in outputs] != [row["v"] for row in fields["f498"]]:
        raise ValueError("configured and resolved output orders differ")
    chain_nodes = [row["chain"] for row in profile.FieldsValue["d5c0"]["f2a8"]]
    return {
        "sha256": sha256(data).hexdigest(),
        "profile": {**record(profile), "id": NativeNodeId(profile)},
        "chains": [record(node) for node in chain_nodes],
        "boss": {**record(boss), "id": NativeNodeId(boss), "name": fields["f18"].FieldsValue["f08"]},
        "outputs": outputs,
        "has_body_chooser": [fields[key] for key in ("has_f4a8", "has_f4b0", "has_f4c0")],
        "save_subtypes": [fields["f540"], fields["f544"]],
        "end": {**record(end), "is_reversed": extrusion.IsReversed, "mode": str(extrusion.ModeValue)},
        "display": record(end.FieldsValue["f18"]),
        "driver": {**record(driver.Parameter), "name": driver.DepthValue.name, "depth_mm": driver.DepthValue.value_mm,
                   "owner": dict(driver.DepthValue.TypedOwner)},
    }


if __name__ == "__main__":
    revision = pinned_reader(sys.argv[1])
    print(json.dumps({"revision": revision, "cases": [inspect(Path(path)) for path in sys.argv[2:]]},
                     sort_keys=True, allow_nan=False, separators=(",", ":")))
