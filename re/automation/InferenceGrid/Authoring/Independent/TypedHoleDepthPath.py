# SPDX-License-Identifier: MIT
"""Reviewed typed source path for the blind sketch-hole depth projection."""
import json


def DepthPath():
    return dict(
        schema_version=1,
        anchor="owned_blind_sketch_hole_end",
        root=dict(record_class="moEndSpec_c", schema=1),
        steps=[
            dict(field="f18", record_class="moDisplayDistanceDim_c", schema=1),
            dict(field="f850", row_field="o", record_class="moFeatureDimHandle_c", schema=1,
                 null_fields=["fe8", "f100"]),
            dict(field="ff0", record_class="ParallelPlaneDistanceDim_c", schema=1),
            dict(field="f28", record_class="moLengthParameter_c", schema=1),
        ],
        scalar=dict(field="f58", encoding="f64le", unit="m", branch=dict(field="f68", value=0)),
    )


def RequireDepthPath(path):
    if json.dumps(path, sort_keys=True, allow_nan=False) != json.dumps(DepthPath(), sort_keys=True):
        raise ValueError("unreviewed blind sketch-hole typed depth path")
    return path


def ModelDepthPath(model):
    paths = model.get("typed_source_paths")
    if not isinstance(paths, dict) or set(paths) != {"depth_m"}:
        raise ValueError("depth model lacks its reviewed typed source path; refreeze qualification")
    return RequireDepthPath(paths["depth_m"])


def ResolveDepthPath(root, path, read_node, read_rows):
    path = RequireDepthPath(path)
    spec = path["root"]
    owners = [read_node(root, spec["record_class"], spec["schema"])]
    for step in path["steps"]:
        parent = owners[-1]
        value = parent.FieldsValue.get(step["field"])
        if "row_field" in step:
            rows = read_rows(value)
            if len(rows) != 1:
                raise ValueError("blind sketch-hole depth does not own one display handle")
            value = rows[0].get(step["row_field"])
        child = read_node(value, step["record_class"], step["schema"])
        if not parent.StartOffset < child.StartOffset < child.EndOffset <= parent.EndOffset:
            raise ValueError("sketch-hole depth ownership escapes its typed local end record")
        if any(child.FieldsValue.get(field) is not None for field in step.get("null_fields", ())):
            raise ValueError("blind sketch-hole depth handle is outside the local branch")
        owners.append(child)
    scalar = path["scalar"]
    branch = scalar["branch"]
    value = owners[-1].FieldsValue.get(branch["field"])
    if type(value) is not int or value != branch["value"]:
        raise ValueError("alternate sketch-hole depth parameter branch")
    return owners, owners[-1].FieldsValue.get(scalar["field"])
