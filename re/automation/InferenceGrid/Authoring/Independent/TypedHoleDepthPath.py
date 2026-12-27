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


def CompileDepthPath(path):
    """Lower the reviewed descriptor into a walker with immutable selectors."""
    path = RequireDepthPath(path)
    root_class = path["root"]["record_class"]
    root_schema = path["root"]["schema"]
    steps = tuple(
        (step["field"], step.get("row_field"), step["record_class"], step["schema"],
         tuple(step.get("null_fields", ())))
        for step in path["steps"]
    )
    scalar_field = path["scalar"]["field"]
    branch_field = path["scalar"]["branch"]["field"]
    branch_value = path["scalar"]["branch"]["value"]

    def resolve(root, read_node, read_rows):
        owners = [read_node(root, root_class, root_schema)]
        for field, row_field, record_class, schema, null_fields in steps:
            parent = owners[-1]
            value = parent.FieldsValue.get(field)
            if row_field is not None:
                rows = read_rows(value)
                if len(rows) != 1:
                    raise ValueError("blind sketch-hole depth does not own one display handle")
                value = rows[0].get(row_field)
            child = read_node(value, record_class, schema)
            if not parent.StartOffset < child.StartOffset < child.EndOffset <= parent.EndOffset:
                raise ValueError("sketch-hole depth ownership escapes its typed local end record")
            if any(child.FieldsValue.get(field) is not None for field in null_fields):
                raise ValueError("blind sketch-hole depth handle is outside the local branch")
            owners.append(child)
        value = owners[-1].FieldsValue.get(branch_field)
        if type(value) is not int or value != branch_value:
            raise ValueError("alternate sketch-hole depth parameter branch")
        return owners, owners[-1].FieldsValue.get(scalar_field)

    return resolve
