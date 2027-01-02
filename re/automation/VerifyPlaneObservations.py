"""Check retained plane observations against their published document and receipt."""

import argparse
import base64
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    document = json.loads((args.output / "document.json").read_text(encoding="utf-8"))
    receipt = json.loads((args.output / "receipt.json").read_text(encoding="utf-8"))
    planes = {item["id"]: item for item in document["support_planes"]["$tuple"]}
    checked = 0
    for index, feature in enumerate(document["feature_timeline"]["$tuple"]):
        definition = feature.get("definition") or {}
        data = definition.get("object_data", {})
        observation = data.get("plane_observation")
        if observation is None:
            continue
        plane = planes[observation["support_plane_id"]]
        attributes = plane["attributes"]
        spans = feature["provenance"]["spans"]["$tuple"]
        if len(spans) != 1:
            raise ValueError("plane feature lacks one source span")
        span = spans[0]
        start = observation["frame_offset"]
        end = start + observation["frame_length"]
        retained = base64.b64decode(data["record_data"]["$bytes"], validate=True)
        if not (
            definition["$type"] == "NativeFeatureDefinition"
            and observation["status"] == "partial_unverified"
            and observation["kind"] == "plane_frame"
            and not attributes["principal"]
            and observation["frame_offset"] == attributes["native_frame_offset"]
            and observation["frame_length"] == attributes["native_frame_length"]
            and observation["reference_plane_ids"] == attributes["native_reference_ids"]
            and span["stream"] == observation["stream"]
            and span["offset"] <= start < end <= span["offset"] + span["length"]
            and len(retained) == span["length"]
            and any(
                issue["path"] == f"/feature_timeline/$tuple/{index}/definition"
                and issue["reason"] == "native_only_record"
                for issue in receipt["unresolved"]
            )
        ):
            raise ValueError(f"plane observation {index} lacks retained ownership evidence")
        checked += 1
    print(json.dumps({"checked": checked}, sort_keys=True))


if __name__ == "__main__":
    main()
