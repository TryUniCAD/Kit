# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
from json import dumps, loads
from math import hypot
from pathlib import Path


PATTERN_DIRECTION_SKETCH = "PatternDirectionSketch"
SKETCH_DIRECTION_ENDPOINTS_MM = ((2, 3, 0), (38, 18, 0))


def GuidedSketchCurveCenters():
    start, end = SKETCH_DIRECTION_ENDPOINTS_MM
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    return [(5 + step * dx / length, 5 + step * dy / length) for step in (0, 15, 30)]


def GuidedPatternProgram(case, descriptor):
    path=Path(__file__).resolve().parents[3] / "FeatureRecipeSpecs.json"
    if path.is_symlink() or not path.is_file(): raise ValueError("block seed source is not a regular file")
    raw=path.read_bytes()
    if len(raw)>4*1024*1024: raise ValueError("seed source exceeds limit")
    pin=sha256(dumps(loads(raw)["seeds"]["block"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    if pin!="f08a4a1dea51c0b61ca84e11ff28d1d058eac440fcfaa4d9b27fb9dc25b546dd": raise ValueError("written block seed changed")
    method=case["recipe"].removeprefix("pattern-")
    operation = {"kind": "guided_pattern", "method": method, "effect": descriptor["effect"],
                 "feature_name": "GuidedPatternFeature"}
    if "pattern_direction_study" in case["options"]:
        operation["direction_sketch"] = PATTERN_DIRECTION_SKETCH
    return {"schema":1,"recipe_sha256":descriptor["written_recipe_sha256"],"seed":{"kind":"block","source_sha256":pin},
            "profile":{"kind":"pattern_seed","recipe":case["recipe"]},
            "operation":operation,"bindings":{}}
