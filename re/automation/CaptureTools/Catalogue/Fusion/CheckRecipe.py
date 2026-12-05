# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose, isfinite, pi, tau

from CaptureTools.Catalogue.Fusion.CompileFusion import CompileFusion, RecipeUnit
from CaptureTools.Catalogue.Fusion.ExpectRecipe import ExpectRecipe


def IsNear(Value, Target):
    return (
        type(Value) in (int, float)
        and isfinite(Value)
        and isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-6)
    )


def SameVector(Actual, Expected):
    if (
        not isinstance(Actual, list)
        or len(Actual) != len(Expected)
        or not all(
            IsNear(Value, Target)
            for Value, Target in zip(Actual, Expected, strict=True)
        )
    ):
        raise RuntimeError("fusion recipe vector differs from independent expectation")


def CheckDefinition(Reading, Normal):
    Recipe, Values = Normal["recipe"], Normal["parameters"]
    Definition = Reading["recipe_definition"]
    if (
        Definition["type"] != Normal["options"]["program"]["feature_type"]
        or Definition["parametric"] is not True
    ):
        raise RuntimeError("fusion lost the requested parametric feature class")
    if set(Definition["parameters"]) != set(Values):
        raise RuntimeError("fusion omitted native driving parameter bindings")
    for Name, Value in Values.items():
        Parameter = Definition["parameters"][Name]
        Actual = Parameter["value_internal"]
        Actual = Actual * 10 if RecipeUnit(Normal, Name) == "mm" else Actual
        if not IsNear(Actual, Value) or (
            Name != "seed_width_mm" and Parameter["dependencies"] != [Name]
        ):
            raise RuntimeError(f"fusion lost the live native recipe binding {Name}")
    if Recipe == "hole-simple":
        SameVector(Definition["position_mm"], [10, 10, 10])
        SameVector(Definition["direction"], [0, 0, -1])
        if (
            Definition["extent_type"] != "DistanceExtentDefinition"
            or not IsNear(Definition["tip_angle"]["value_internal"], pi)
            or Definition["default_direction"] is not True
            or Definition["hole_type"] != 0
            or Definition["tap_type"] != 0
        ):
            raise RuntimeError("fusion hole is not the simple blind flat bottom recipe")
    elif Recipe == "chamfer-distance-distance":
        if (
            Definition["edge_set_type"] != "TwoDistancesChamferEdgeSet"
            or Definition["tangent_chain"] is not False
            or len(Definition["input_edges"]) != 1
        ):
            raise RuntimeError("fusion chamfer changed edge set semantics")
        for Point in Definition["input_edges"][0]:
            if (
                not IsNear(Point[0], 40)
                or not IsNear(Point[1], 20)
                or not any(IsNear(Point[2], Height) for Height in (0, 10))
            ):
                raise RuntimeError("fusion chamfer references the wrong seed edge")
        SameVector(
            Reading["chamfer_legs_mm"],
            [Values["distance_x_mm"], Values["distance_y_mm"]],
        )
    elif Recipe in ("pattern-linear", "pattern-circular"):
        ExpectedType = "ExtrudeFeature" if Recipe == "pattern-linear" else "HoleFeature"
        if (
            Definition["input_entities"]
            != [{"type": ExpectedType, "name": "PatternSeed"}]
            or Definition["suppressed_ids"] != []
            or Definition["compute_option"] != (2 if Recipe == "pattern-linear" else 1)
        ):
            raise RuntimeError("fusion pattern changed seed or suppression semantics")
        if Recipe == "pattern-linear":
            SameVector(Definition["direction"], [1, 0, 0])
            if (
                not IsNear(Definition["spacing"]["value_internal"], 1.5)
                or not IsNear(Definition["quantity_two"]["value_internal"], 1)
                or Definition["distance_type"] != 1
                or Definition["symmetric_one"] is not False
                or Definition["symmetric_two"] is not False
            ):
                raise RuntimeError(
                    "fusion rectangular pattern changed spacing semantics"
                )
        else:
            SameVector(Definition["axis_direction"], [0, 0, 1])
            if (
                not IsNear(Definition["total_angle"]["value_internal"], tau)
                or Definition["symmetric"] is not False
            ):
                raise RuntimeError("fusion circular pattern changed angular semantics")
    elif Recipe in ("mirror-body", "move-body", "scale-body"):
        Entities = Definition["input_entities"]
        if len(Entities) != 1 or Entities[0]["type"] != "BRepBody":
            raise RuntimeError("fusion transform did not reference one native body")
        if Recipe == "mirror-body":
            SameVector(Definition["plane_origin_mm"], [0, 0, 0])
            SameVector(Definition["plane_normal"], [1, 0, 0])
            if Definition["combine"] is not False:
                raise RuntimeError("fusion mirrored bodies were unexpectedly combined")
        elif Recipe == "move-body":
            if (
                Definition["definition_type"] != "MoveFeatureTranslateXYZDefinition"
                or Definition["design_space"] is not True
                or not IsNear(Definition["y_distance"]["value_internal"], 0)
                or not IsNear(Definition["z_distance"]["value_internal"], 0)
            ):
                raise RuntimeError(
                    "fusion move lost its editable design space translation"
                )
        else:
            SameVector(Definition["point_mm"], [0, 0, 0])
            if Definition["uniform"] is not True:
                raise RuntimeError("fusion scale is no longer uniform")
    elif Recipe == "offset-face":
        Faces = Definition["input_faces"]
        if (
            len(Faces) != 1
            or Faces[0]["type"] != "Plane"
            or not IsNear(Faces[0]["origin_mm"][2], 10)
        ):
            raise RuntimeError("fusion offset lost its planar seed top face")
        SameVector(Faces[0]["normal"], [0, 0, 1])


def CheckRecipe(Reading, Case):
    Normal = CompileFusion(Case)
    Expected = ExpectRecipe(Normal)
    if (
        Reading["design_type"] != "parametric"
        or not Reading["feature_tree"]
        or any(
            Feature["health"]["state"] != "healthy"
            or Feature["suppressed"]
            or Feature["rolled_back"]
            for Feature in Reading["feature_tree"]
        )
    ):
        raise RuntimeError("fusion recipe history is missing unhealthy or inactive")
    Matches = [
        Feature
        for Feature in Reading["feature_tree"]
        if Feature["name"] == "RecipeFeature"
    ]
    if (
        len(Matches) != 1
        or Matches[0]["type"] != Normal["options"]["program"]["feature_type"]
    ):
        raise RuntimeError("fusion timeline omitted the requested native feature")
    History = [("SeedProfile", "Sketch"), ("SeedExtrusion", "ExtrudeFeature")]
    if Normal["recipe"] == "pattern-linear":
        History.extend(
            [("PatternProfile", "Sketch"), ("PatternSeed", "ExtrudeFeature")]
        )
    elif Normal["recipe"] == "pattern-circular":
        History.append(("PatternSeed", "HoleFeature"))
    History.append(("RecipeFeature", Normal["options"]["program"]["feature_type"]))
    if [
        (Feature["name"], Feature["type"]) for Feature in Reading["feature_tree"]
    ] != History:
        raise RuntimeError(
            "fusion recipe history differs from its complete native operation roster"
        )
    if (
        Reading["body_count"] != Expected["body_count"]
        or len(Reading["bodies"]) != Expected["body_count"]
        or not all(Body["solid"] is True for Body in Reading["bodies"])
    ):
        raise RuntimeError("fusion recipe solid body roster differs")
    if not IsNear(Reading["volume_mm3"], Expected["volume_mm3"]):
        raise RuntimeError("fusion recipe volume differs from analytic expectation")
    SameVector(Reading["center_of_mass_mm"], Expected["center_of_mass_mm"])
    Remaining = list(Reading["bodies"])
    for Body in Expected["bodies"]:
        Matches = [
            Actual
            for Actual in Remaining
            if IsNear(Actual["volume_mm3"], Body["volume_mm3"])
            and all(
                IsNear(Value, Target)
                for Row, Targets in zip(
                    Actual["bounding_box_mm"], Body["bounds_mm"], strict=True
                )
                for Value, Target in zip(Row, Targets, strict=True)
            )
        ]
        if len(Matches) != 1:
            raise RuntimeError("fusion recipe body mass or bounds differ")
        Remaining.remove(Matches[0])
    Parameters = {Parameter["name"]: Parameter for Parameter in Reading["parameters"]}
    if len(Parameters) != len(Reading["parameters"]):
        raise RuntimeError("fusion recipe parameter names are ambiguous")
    for Name, Value in Normal["parameters"].items():
        Parameter = Parameters.get(Name)
        if Parameter is None or not IsNear(
            Parameter["value_internal"]
            * (10 if RecipeUnit(Normal, Name) == "mm" else 1),
            Value,
        ):
            raise RuntimeError(
                "fusion recipe did not retain the requested driving value"
            )
    for Name, Value in (
        (("seed_height_mm", 10), ("seed_depth_mm", 20))
        if Normal["recipe"] != "pattern-circular"
        else (("seed_height_mm", 10), ("seed_diameter_mm", 20))
    ):
        if Name not in Parameters or not IsNear(
            Parameters[Name]["value_internal"] * 10, Value
        ):
            raise RuntimeError("fusion recipe seed dimensions changed")
    Calls = Reading["authoring_calls"]
    if (
        not isinstance(Calls, list)
        or not Calls
        or any("error" in Call for Call in Calls)
        or not any(Call["call"].endswith("Features.add") for Call in Calls)
    ):
        raise RuntimeError("fusion recipe omitted its successful authoring call ledger")
    if (
        not IsNear(Reading["surface_area_mm2"], Reading["surface_area_mm2"])
        or Reading["surface_area_mm2"] <= 0
    ):
        raise RuntimeError("fusion recipe omitted native surface area")
    CheckDefinition(Reading, Normal)
    return {
        "status": "verified",
        "compute_all_return": True,
        "expected": Expected,
        "observed": Reading,
    }
