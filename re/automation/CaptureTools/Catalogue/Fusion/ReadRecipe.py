# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import loads

from CaptureTools.Catalogue.Fusion.CompileFusion import CompileFusion
from CaptureTools.Catalogue.Fusion.FusionChamfer import ChamferLegs


def ReadParameter(Parameter):
    if Parameter is None:
        raise RuntimeError("fusion omitted a native recipe model parameter")
    Dependencies = Parameter.dependencyParameters
    return {
        "name": Parameter.name,
        "expression": Parameter.expression,
        "value_internal": Parameter.value,
        "unit": Parameter.unit,
        "dependencies": [
            Dependencies.item(Index).name for Index in range(Dependencies.count)
        ],
    }


def ReadVector(Vector):
    return [Vector.x, Vector.y, Vector.z]


def ReadEntities(Entities, Fusion):
    return [
        {
            "type": Entity.objectType.split("::")[-1],
            "name": getattr(Fusion, Entity.objectType.split("::")[-1])
            .cast(Entity)
            .name,
        }
        for Entity in [Entities.item(Index) for Index in range(Entities.count)]
    ]


def ReadDefinition(Feature, Case, Root, Fusion, Core):
    Recipe = Case["recipe"]
    Result = {
        "type": Feature.objectType.split("::")[-1],
        "parametric": Feature.isParametric,
        "parameters": {},
    }
    Parameters = Result["parameters"]
    if Recipe == "hole-simple":
        Parameters["diameter_mm"] = ReadParameter(Feature.holeDiameter)
        Parameters["hole_depth_mm"] = ReadParameter(
            Fusion.DistanceExtentDefinition.cast(Feature.extentDefinition).distance
        )
        Result.update(
            position_mm=[Value * 10 for Value in ReadVector(Feature.position)],
            direction=ReadVector(Feature.direction),
            tip_angle=ReadParameter(Feature.tipAngle),
            extent_type=Feature.extentDefinition.objectType.split("::")[-1],
            hole_type=Feature.holeType,
            tap_type=Feature.holeTapType,
            default_direction=Feature.isDefaultDirection,
        )
    elif Recipe == "chamfer-distance-distance":
        if Feature.edgeSets.count != 1:
            raise RuntimeError("fusion chamfer must retain one edge set")
        EdgeSet = Fusion.TwoDistancesChamferEdgeSet.cast(Feature.edgeSets.item(0))
        Parameters["distance_x_mm"] = ReadParameter(EdgeSet.distanceOne)
        Parameters["distance_y_mm"] = ReadParameter(EdgeSet.distanceTwo)
        Edges = EdgeSet.edges
        Result.update(
            edge_set_type=EdgeSet.objectType.split("::")[-1],
            is_flipped=EdgeSet.isFlipped,
            tangent_chain=EdgeSet.isTangentChain,
            input_edges=[
                [
                    [Point.x * 10, Point.y * 10, Point.z * 10]
                    for Point in (
                        Fusion.BRepEdge.cast(Edges.item(Index)).startVertex.geometry,
                        Fusion.BRepEdge.cast(Edges.item(Index)).endVertex.geometry,
                    )
                ]
                for Index in range(Edges.count)
            ],
        )
    elif Recipe == "pattern-linear":
        Parameters["count"] = ReadParameter(Feature.quantityOne)
        Result.update(
            input_entities=ReadEntities(Feature.inputEntities, Fusion),
            direction=ReadVector(Feature.directionOne),
            spacing=ReadParameter(Feature.distanceOne),
            quantity_two=ReadParameter(Feature.quantityTwo),
            distance_type=Feature.patternDistanceType,
            symmetric_one=Feature.isSymmetricInDirectionOne,
            symmetric_two=Feature.isSymmetricInDirectionTwo,
            suppressed_ids=list(Feature.suppressedElementsIds),
            compute_option=Feature.patternComputeOption,
        )
    elif Recipe == "pattern-circular":
        Parameters["count"] = ReadParameter(Feature.quantity)
        Result.update(
            input_entities=ReadEntities(Feature.inputEntities, Fusion),
            axis_direction=ReadVector(
                Fusion.ConstructionAxis.cast(Feature.axis).geometry.direction
            ),
            total_angle=ReadParameter(Feature.totalAngle),
            symmetric=Feature.isSymmetric,
            suppressed_ids=list(Feature.suppressedElementsIds),
            compute_option=Feature.patternComputeOption,
        )
    elif Recipe == "mirror-body":
        Parameters["seed_width_mm"] = ReadParameter(
            Root.parentDesign.allParameters.itemByName("seed_width_mm")
        )
        Plane = Fusion.ConstructionPlane.cast(Feature.mirrorPlane).geometry
        Result.update(
            input_entities=ReadEntities(Feature.inputEntities, Fusion),
            combine=Feature.isCombine,
            plane_origin_mm=[Value * 10 for Value in ReadVector(Plane.origin)],
            plane_normal=ReadVector(Plane.normal),
        )
    elif Recipe == "move-body":
        Definition = Fusion.MoveFeatureTranslateXYZDefinition.cast(Feature.definition)
        Parameters["dx_mm"] = ReadParameter(Definition.xDistance)
        Result.update(
            input_entities=ReadEntities(Feature.inputEntities, Fusion),
            definition_type=Definition.objectType.split("::")[-1],
            design_space=Definition.isDesignSpace,
            y_distance=ReadParameter(Definition.yDistance),
            z_distance=ReadParameter(Definition.zDistance),
        )
    elif Recipe == "scale-body":
        Parameters["scale_factor"] = ReadParameter(Feature.scaleFactor)
        Result.update(
            input_entities=ReadEntities(Feature.inputEntities, Fusion),
            uniform=Feature.isUniform,
            point_mm=[
                Value * 10
                for Value in ReadVector(
                    Fusion.ConstructionPoint.cast(Feature.point).geometry
                )
            ],
        )
    elif Recipe == "offset-face":
        Parameters["distance_mm"] = ReadParameter(Feature.distance)
        Result["input_faces"] = [
            {
                "type": Face.geometry.objectType.split("::")[-1],
                "origin_mm": [
                    Value * 10
                    for Value in ReadVector(Core.Plane.cast(Face.geometry).origin)
                ],
                "normal": ReadVector(Core.Plane.cast(Face.geometry).normal),
            }
            for Face in Feature.inputFaces
        ]
    else:
        raise ValueError("fusion recipe has no native definition reader")
    return Result


def ReadRecipe(Helper, Document, Case):
    Normal = CompileFusion(Case)
    Design = Helper["design_of"](Document)
    Root = Design.rootComponent
    Reading = Helper["measure"](Document, "catalogue fusion recipe verification")
    Features = [
        Design.timeline.item(Index).entity
        for Index in range(Design.timeline.count)
        if Design.timeline.item(Index).entity is not None
        and Design.timeline.item(Index).name == "RecipeFeature"
    ]
    if len(Features) != 1:
        raise RuntimeError("fusion lost the uniquely named recipe feature")
    Fusion, Core = Helper["adsk"].fusion, Helper["adsk"].core
    Feature = getattr(Fusion, Normal["options"]["program"]["feature_type"]).cast(
        Features[0]
    )
    if Feature is None:
        raise RuntimeError(
            "fusion timeline entity does not cast to the requested recipe type"
        )
    if Normal["recipe"] == "chamfer-distance-distance":
        Reading["chamfer_legs_mm"] = ChamferLegs(Root.bRepBodies.item(0), Core)
    Calls = Document.attributes.itemByName("KitCapture", "AuthoringCalls")
    if Calls is None:
        raise RuntimeError("fusion archive lost the complete authoring call ledger")
    Reading["authoring_calls"] = loads(Calls.value)
    Reading["surface_area_mm2"] = (
        Root.getPhysicalProperties(Helper["ACCURACY"]).area * 100
    )
    Position = Design.timeline.markerPosition
    if Feature.timelineObject.rollTo(True) is not True:
        raise RuntimeError("fusion refused recipe input history rollback")
    try:
        Reading["recipe_definition"] = ReadDefinition(
            Feature, Normal, Root, Fusion, Core
        )
    finally:
        Design.timeline.markerPosition = Position
    if Design.computeAll() is not True:
        raise RuntimeError(
            "fusion refused restoration after native definition readback"
        )
    return Reading
