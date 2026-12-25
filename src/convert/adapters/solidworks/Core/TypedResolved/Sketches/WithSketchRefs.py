from collections.abc import Sequence
from dataclasses import replace as Replace
from functools import partial as PartialValue

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel, NativeSketch
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindArcSize import (
    BindArcSize,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindOuterPoint import (
    BindOuterPoint,
    SketchNode,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindPatterns import (
    KPatternMark,
    BindPatterns,
)


# only sketch tables and radial sizes are needed after the walk
def KeepSketchMut(
    NodesMut: dict[str, list[ArchiveNode]],
    ReaderValue: GraphReader,
    NodeValue: ArchiveNode,
) -> None:
    del ReaderValue
    ClassValue = NodeValue.ClassValue
    if isinstance(ClassValue, RuntimeClass) and ClassValue.NameValue in NodesMut:
        NodesMut[ClassValue.NameValue].append(NodeValue)


# a marker with neither coordinates nor a proven owner may still be an outer point
def IsUnplaced(Marker: NativeMarker) -> bool:
    return (
        Marker.object_index is not None
        and Marker.coordinates_mm is None
        and Marker.ProxyMetres is None
        and Marker.OriginOwner is None
        and Marker.ProjectedHandles is None
        and Marker.PointSlot is None
    )


# sketches without either ambiguity must not pay for another archive walk
def HasLooseRefs(Sketch: NativeSketch) -> bool:
    return any(IsUnplaced(Marker) for Marker in Sketch.markers) or any(
        Dimension.kind in {"diameter", "radius"}
        and Dimension.CircleOffset is None
        and len(Dimension.operands) == 1
        for Dimension in Sketch.dimensions
    )


# a sketch without the saved relation mark cannot hold a pattern and needs no archive walk
def HasPattern(Sketch: NativeSketch, Archive: SldprtArchive) -> bool:
    return (
        KPatternMark
        in (Archive.get(Sketch.native_stream) or b"")[
            Sketch.native_offset : Sketch.native_end
        ]
    )


# the decoded tables replace only facts that the byte scan could not establish
def BindSketch(
    Sketch: NativeSketch,
    Model: NativeModel,
    Tables: Sequence[ArchiveNode],
    SizesValue: Sequence[ArchiveNode],
) -> NativeSketch:
    try:
        Fields = SketchNode(Tables, Sketch).FieldsValue
        PointRows, ArcRows = NativeRows(Fields.get("points")), NativeRows(
            Fields.get("arcs")
        )
        return Replace(
            Sketch,
            markers=tuple(
                (
                    BindOuterPoint(Marker, Sketch, Model.features, Tables, PointRows)
                    if IsUnplaced(Marker)
                    else Marker
                )
                for Marker in Sketch.markers
            ),
            dimensions=tuple(
                BindArcSize(Dimension, Sketch.markers, SizesValue, ArcRows)
                for Dimension in Sketch.dimensions
            ),
        )
    except (TypeError, ValueError):
        return Sketch


# a later unsupported class cannot change a sketch table that already ended at its own boundary
def WithSketchRefs(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    if not any(
        HasLooseRefs(Sketch) or HasPattern(Sketch, Archive) for Sketch in Model.sketches
    ):
        return Model
    NodesMut: dict[str, list[ArchiveNode]] = {"sgCircleDim": [], "sgSketch": []}
    try:
        _ = ReadNativeLink(
            Archive,
            Model.active_configuration_id,
            ReadSource=None,
            ObserveBody=PartialValue(KeepSketchMut, NodesMut),
        )
    except BodyUnsupported:
        pass
    except (KeyError, TypeError, ValueError):
        return Model
    Tables = NodesMut["sgSketch"]
    return Replace(
        Model,
        sketches=tuple(
            BindPatterns(
                (
                    BindSketch(Sketch, Model, Tables, NodesMut["sgCircleDim"])
                    if HasLooseRefs(Sketch)
                    else Sketch
                ),
                Tables,
            )
            for Sketch in Model.sketches
        ),
    )
