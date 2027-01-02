from collections.abc import Mapping
from dataclasses import replace as Replace
from math import hypot as Hypot, isclose as IsClose

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import (
    LocalPointSlot,
    ReadOriginPoint,
    ReadPointValue,
)
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineIndex import LineIndex
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# a direct external reference must identify a local datum even without a ghost table entry
def DirectOrigin(
    SourceLink: NativeLink,
    TableRow: Mapping[str, object],
    Vertex: PlaneVector,
    Existing: SketchEntity | None,
    SketchId: str,
) -> SketchEntity:
    Point = NativeRecord(TableRow["point"])
    External = RequireNative(Point["ext"], "sgExtEnt_c")
    Wrapper = RequireNative(External.FieldsValue["f08"], "moSketchExtRef_w")
    Component = RequireNative(Wrapper.FieldsValue["f58"], "moCompSketchEntHandle_c")
    Fields = Component.FieldsValue
    Local = RequireNative(Fields["f58"], "moUnitComponent_c").FieldsValue
    ConfigRoot = SourceLink.ConfigValue.RootValue
    Ghosts = NativeRecord(ConfigRoot.FieldsValue["fd90"])
    if (
        TableRow["kind"] != 1
        or Point["fe4"] != 6
        or Point["f20"] != 1
        or Fields["f20"] != 0
        or Fields["f100"] != 1
        or Local["owner"] is not ConfigRoot
        or Local["has_ext"] != 0
        or Ghosts["n"] != 0
        or Ghosts["objects"]
    ):
        raise ValueError("unqualified direct point reference")
    Centre = ReadPointValue(Point)
    Origin, Owner, PointSlot = ReadOriginPoint(SourceLink, Component, Centre)
    Datum = RequireNative(Origin.FieldsValue["pd_f80"], "sgSketch")
    Target = NativeRecord(NativeRows(Datum.FieldsValue["points"])[PointSlot]["point"])
    if (
        Fields["f100"] != Target["f0c"]
        or Centre.point != Vertex
        or (Centre.point.x, Centre.point.y) != (0, 0)
    ):
        raise ValueError("origin identity or coordinates disagree")
    Identity = Existing.id if Existing else f"{SketchId}:origin:{Owner}:{PointSlot}"
    if Existing and (
        Existing.geometry != Centre
        or Existing.attributes.get("object_index") != Point["f0c"]
    ):
        raise ValueError("the existing marker is not the selected proxy")
    Attributes = FreezeMapping(
        {
            **(Existing.attributes if Existing else {}),
            "native_origin_feature_id": Owner,
            "native_origin_point_slot": PointSlot,
            "native_origin_owner": NativeNodeSpan(SourceLink, Origin),
        }
    )
    return SketchEntity(
        Identity,
        GeometryKind.KPoint,
        Centre,
        construction=True,
        fixed=True,
        attributes=Attributes,
        provenance=TypedProvenance(NativeNodeSpan(SourceLink, Component), Identity),
    )


# ordered point handles belong to the owning sketch and cannot be inferred from equal lengths
def PointPair(Fields: Mapping[str, object]) -> tuple[int, int]:
    if Fields["f68"] or Fields["f94"] or Fields["f90"] != 2:
        raise ValueError("inactive relation")
    return LocalPointSlot(RequireNative(Fields["h1"], "sgPointHandle")), LocalPointSlot(
        RequireNative(Fields["h2"], "sgPointHandle")
    )


# the loop and all four saved axes must corroborate the same directed lines
def RectangleEdges(
    Sketch: Sketch,
    Fields: Mapping[str, object],
    Points: tuple[Mapping[str, object], ...],
    Dimensions: Mapping[str, object],
) -> dict[tuple[int, int], SketchEntity]:
    Lines = NativeRows(Fields["lines"])
    AxisRows = NativeRows(Dimensions["log_g1"])
    Edges = Sketch.entities[:4]
    if (len(Points), len(Lines), len(AxisRows), Sketch.closed_profile_entity_ids) != (
        5,
        4,
        4,
        (tuple(Entity.id for Entity in Edges),),
    ):
        raise ValueError("incomplete rectangle")
    Pairs: dict[tuple[int, int], SketchEntity] = {}
    for Index, (LineEntity, TableRow, AxisRow) in enumerate(
        zip(Edges, Lines, AxisRows, strict=True)
    ):
        if not isinstance(LineEntity.geometry, LineGeometry):
            raise ValueError("the perimeter requires line geometry")
        LineRecord = NativeRecord(TableRow["line"])
        Start = LineIndex(LineRecord, "fc8_s", "fc8", 65535)
        Finish = LineIndex(LineRecord, "fcc_s", "fcc", 65535)
        Relation = NativeRecord(AxisRow["d"])
        AxisCode = Relation["f80"]
        if type(AxisCode) is not int:
            raise ValueError("invalid native axis code")
        AxisKind = {4: "horizontal", 5: "vertical"}[AxisCode]
        if (
            (Start, Finish) != (Index, (Index + 1) % 4)
            or LineRecord["f54"] != 4
            or LineEntity.construction
            or TableRow["flags"]
        ):
            raise ValueError("unsupported perimeter")
        if (
            Relation["f68"]
            or Relation["f94"]
            or Relation["f90"] != 2
            or LocalPointSlot(RequireNative(Relation["h1"], "sgLineHandle")) != Index
            or [
                (Constraint.kind, Constraint.references)
                for Constraint in Sketch.constraints
                if Constraint.references == (ConstraintRef(LineEntity.id),)
                and not Constraint.parameter_id
                and Constraint.driving
                and not Constraint.suppressed
            ]
            != [(AxisKind, (ConstraintRef(LineEntity.id),))]
        ):
            raise ValueError("axis owner differs")
        if (
            AxisKind == "horizontal"
            and LineEntity.geometry.start.y != LineEntity.geometry.end.y
        ) or (
            AxisKind == "vertical"
            and LineEntity.geometry.start.x != LineEntity.geometry.end.x
        ):
            raise ValueError("the saved axis disagrees with the line")
        for PointSlot, Vertex in (
            (Start, LineEntity.geometry.start),
            (Finish, LineEntity.geometry.end),
        ):
            Point = NativeRecord(Points[PointSlot]["point"])
            if (
                Points[PointSlot]["kind"]
                or Point["ext"] is not None
                or ReadPointValue(Point).point != Vertex
            ):
                raise ValueError("point table disagrees with line")
        Pairs[Start, Finish] = LineEntity
    return Pairs


# each distance needs a unique driver and edge before any public relation can change
def DistanceOwners(
    Document: CadDocument,
    Sketch: Sketch,
    Dimensions: Mapping[str, object],
    Edges: Mapping[tuple[int, int], SketchEntity],
) -> dict[str, tuple[ArchiveNode, str]]:
    Parameters = {
        Parameter.id: Parameter
        for Parameter in Document.parameters
        if Parameter.id in Sketch.parameter_ids
    }
    Saved: dict[str, tuple[ArchiveNode, str]] = {}
    for TableRow in NativeRows(Dimensions["val_g2"]):
        NativeNode = RequireNative(TableRow["d"], "sgPntPntDist")
        Fields = NativeNode.FieldsValue
        LineEntity = Edges[PointPair(Fields)]
        Driver = RequireNative(Fields["f28"], "moLengthParameter_c")
        DriverName = ReadNativeName(Driver)
        (Param,) = (
            Parameter
            for Parameter in Parameters.values()
            if Parameter.name == DriverName
        )
        Length = RequireScalar(Driver.FieldsValue["f58"]) * 1000
        if (
            not isinstance(LineEntity.geometry, LineGeometry)
            or Param.owner_id
            != f"sldprt:feature:{Sketch.attributes['native_object_id']}"
            or str(Param.role) != "driving"
        ):
            raise ValueError("distance lacks a sketch driver")
        Start, Finish = LineEntity.geometry.start, LineEntity.geometry.end
        if (
            Fields["f80"] != 1
            or Fields["fa0"]
            or Driver.FieldsValue["f68"]
            or Param.id in Saved
            or Param.value.unit != "mm"
            or Length <= 0
            or not IsClose(Length, RequireScalar(Param.value.value), rel_tol=1e-12)
            or not IsClose(
                Length, Hypot(Start.x - Finish.x, Start.y - Finish.y), rel_tol=1e-12
            )
        ):
            raise ValueError("distance driver disagrees with edge")
        Saved[Param.id] = (NativeNode, LineEntity.id)
    if (
        len(Saved) != 2
        or set(Saved) != set(Sketch.parameter_ids)
        or len({Value[1] for Value in Saved.values()}) != 2
    ):
        raise ValueError("distance ownership is ambiguous")
    return Saved


# explicit unsigned distance records supersede axis estimates from the marker reader
def SavedDistances(
    SourceLink: NativeLink,
    Document: CadDocument,
    Sketch: Sketch,
    Dimensions: Mapping[str, object],
    Edges: Mapping[tuple[int, int], SketchEntity],
) -> list[SketchRelation]:
    Saved = DistanceOwners(Document, Sketch, Dimensions, Edges)
    Rules: list[SketchRelation] = []
    for Relation in Sketch.constraints:
        if Relation.parameter_id is None:
            Rules.append(Relation)
            continue
        NativeNode, EdgeId = Saved.pop(Relation.parameter_id)
        if (
            Relation.kind not in ("distance_x", "distance_y")
            or Relation.suppressed
            or not Relation.driving
        ):
            raise ValueError("unexpected prior dimension")
        Rules.append(
            Replace(
                Relation,
                kind="distance",
                references=(
                    ConstraintRef(EdgeId, "start"),
                    ConstraintRef(EdgeId, "end"),
                ),
                provenance=TypedProvenance(
                    NativeNodeSpan(SourceLink, NativeNode), Relation.id
                ),
                attributes=FreezeMapping(
                    {
                        **Relation.attributes,
                        "native_distance_class": NativeNode.ClassValue.NameValue,
                        "native_point_slots": PointPair(NativeNode.FieldsValue),
                    }
                ),
            )
        )
    if Saved:
        raise ValueError("missing public driver")
    return Rules


# publish the datum and its relation together so no dangling endpoint can escape
def SizedSketch(
    SourceLink: NativeLink,
    Document: CadDocument,
    Sketch: Sketch,
    NativeNode: ArchiveNode,
) -> Sketch:
    Fields = NativeNode.FieldsValue
    Dimensions = NativeRecord(Fields["dims"])
    Points = NativeRows(Fields["points"])
    if any(
        Value
        for FieldName, Value in Dimensions.items()
        if FieldName
        not in {"ng2", "val_g2", "nlog1", "log_g1", "nlog2", "log_g2", "f118"}
    ) or (Dimensions["ng2"], Dimensions["nlog1"], Dimensions["nlog2"]) != (2, 4, 1):
        raise ValueError("unsupported rectangle constraints")
    if (
        len(
            [
                Relation
                for Relation in Sketch.constraints
                if not Relation.attributes.get("inferred")
            ]
        )
        != 6
    ):
        raise ValueError("unrecognized public relations")
    Edges = RectangleEdges(Sketch, Fields, Points, Dimensions)
    Rules = SavedDistances(SourceLink, Document, Sketch, Dimensions, Edges)
    (TableRow,) = NativeRows(Dimensions["log_g2"])
    Coincidence = NativeRecord(TableRow["d"])
    if (
        Coincidence["f80"] != 9
        or PointPair(Coincidence) != (4, 0)
        or len(Sketch.entities) not in (4, 5)
    ):
        raise ValueError("unqualified corner")
    First = Edges[0, 1]
    if not isinstance(First.geometry, LineGeometry):
        raise ValueError("the corner requires a line")
    Datum = DirectOrigin(
        SourceLink,
        Points[4],
        First.geometry.start,
        Sketch.entities[4] if len(Sketch.entities) == 5 else None,
        Sketch.id,
    )
    Identity = f"{Sketch.id}:origin-coincidence"
    Rules.append(
        SketchRelation(
            Identity,
            "coincident",
            (ConstraintRef(Datum.id), ConstraintRef(First.id, "start")),
            provenance=TypedProvenance(
                NativeNodeSpan(SourceLink, NativeNode), Identity
            ),
            attributes=FreezeMapping(
                {
                    "native_code": Coincidence["f80"],
                    "native_point_slots": PointPair(Coincidence),
                    "embedded_path": "dims.log_g2[0]",
                }
            ),
        )
    )
    return Replace(
        Sketch, entities=(*Sketch.entities[:4], Datum), constraints=tuple(Rules)
    )
