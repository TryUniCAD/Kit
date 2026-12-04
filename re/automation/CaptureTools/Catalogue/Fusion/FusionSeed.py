# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


def SeedExtrude(Calls, Root, Profile, Depth, Operation, Name):
    Features = Root.features.extrudeFeatures
    Input = Calls.Call(
        "ExtrudeFeatures.createInput", Features.createInput, Profile, Operation
    )
    Extent = Calls.Call(
        "DistanceExtentDefinition.create",
        Calls.Fusion.DistanceExtentDefinition.create,
        Calls.Value(Depth),
    )
    Calls.Call(
        "ExtrudeFeatureInput.setOneSideExtent",
        Input.setOneSideExtent,
        Extent,
        Calls.Fusion.ExtentDirections.PositiveExtentDirection,
    )
    Feature = Calls.Call("ExtrudeFeatures.add", Features.add, Input)
    Calls.Set(Feature, "name", Name)
    return Feature


def SeedCircle(Calls, Root, Support, Center, Diameter, Name):
    Sketch = Calls.Call("Sketches.add", Root.sketches.add, Support)
    Calls.Set(Sketch, "name", Name)
    Local = Calls.Call(
        "Sketch.modelToSketchSpace", Sketch.modelToSketchSpace, Calls.Point(*Center)
    )
    Circle = Calls.Call(
        "SketchCircles.addByCenterRadius",
        Sketch.sketchCurves.sketchCircles.addByCenterRadius,
        Local,
        Diameter / 20,
    )
    Calls.Set(Circle.centerSketchPoint, "isFixed", True)
    Dimension = Calls.Call(
        "SketchDimensions.addDiameterDimension",
        Sketch.sketchDimensions.addDiameterDimension,
        Circle,
        Calls.Point(Diameter, Diameter, 0),
        True,
    )
    return Sketch, Dimension.parameter


def BuildSeed(Calls, Application, Case):
    Document, Design, Root = Calls.Call(
        "new_design", Calls.Helper["new_design"], Application
    )
    if Case["recipe"] == "pattern-circular":
        Sketch, Diameter = SeedCircle(
            Calls, Root, Root.xYConstructionPlane, [0, 0, 0], 20, "SeedProfile"
        )
        Calls.Set(Diameter, "name", "seed_diameter_mm")
        Calls.Set(Diameter, "expression", "20 mm")
    else:
        Sketch = Calls.Call("Sketches.add", Root.sketches.add, Root.xYConstructionPlane)
        Calls.Set(Sketch, "name", "SeedProfile")
        Width = Case["parameters"].get("seed_width_mm", 40)
        Lines = Calls.Call(
            "SketchLines.addTwoPointRectangle",
            Sketch.sketchCurves.sketchLines.addTwoPointRectangle,
            Calls.Point(0, 0, 0),
            Calls.Point(Width, 20, 0),
        )
        Bottom = Calls.Fusion.SketchLine.cast(Lines.item(0))
        Calls.Call(
            "GeometricConstraints.addCoincident",
            Sketch.geometricConstraints.addCoincident,
            Bottom.startSketchPoint,
            Sketch.originPoint,
        )
        for Index, Name, Expression, Orientation in (
            (
                0,
                "seed_width_mm",
                f"{Width:.17g} mm",
                Calls.Fusion.DimensionOrientations.HorizontalDimensionOrientation,
            ),
            (
                1,
                "seed_depth_mm",
                "20 mm",
                Calls.Fusion.DimensionOrientations.VerticalDimensionOrientation,
            ),
        ):
            Line = Calls.Fusion.SketchLine.cast(Lines.item(Index))
            Dimension = Calls.Call(
                "SketchDimensions.addDistanceDimension",
                Sketch.sketchDimensions.addDistanceDimension,
                Line.startSketchPoint,
                Line.endSketchPoint,
                Orientation,
                Calls.Point(Width + 5, 25, 0),
                True,
            )
            Calls.Set(Dimension.parameter, "name", Name)
            Calls.Set(Dimension.parameter, "expression", Expression)
    if Sketch.profiles.count != 1:
        raise RuntimeError("fusion seed must have one closed profile")
    Feature = SeedExtrude(
        Calls,
        Root,
        Sketch.profiles.item(0),
        "10 mm",
        Calls.Fusion.FeatureOperations.NewBodyFeatureOperation,
        "SeedExtrusion",
    )
    Distance = Calls.Fusion.DistanceExtentDefinition.cast(Feature.extentOne).distance
    Calls.Set(Distance, "name", "seed_height_mm")
    if Root.bRepBodies.count != 1:
        raise RuntimeError("fusion seed must have one solid body")
    Calls.Set(Root.bRepBodies.item(0), "name", "SeedBody")
    return Document, Design, Root, Feature
