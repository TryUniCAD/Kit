from collections.abc import Sequence
from contextlib import suppress as Suppress
from dataclasses import replace as Replace
from functools import partial as PartialValue

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel, NativeSketch
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.TypedResolved.BindSettings import (
    KSettingClasses,
    BindSettings,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindArcSize import (
    BindArcSize,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindCurvePoints import (
    BindCurvePoints,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindOuterPoint import (
    BindOuterPoint,
    SketchNode,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindPatterns import (
    KPatternMark,
    BindPatterns,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindRelations import (
    BindRelations,
    HasRepeats,
)
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindShapes import (
    BindShapes,
    HasLooseShapes,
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


# a sketch whose markers and tables disagree keeps the scanned shapes
def WithShapes(
    Sketch: NativeSketch, Model: NativeModel, Tables: Sequence[ArchiveNode]
) -> NativeSketch:
    if not HasLooseShapes(Sketch, Model.features):
        return Sketch
    try:
        return BindShapes(Sketch, SketchNode(Tables, Sketch).FieldsValue)
    except (TypeError, ValueError):
        return Sketch


# relations that cannot all be named leave the sketch without a relation list
def WithRelations(Sketch: NativeSketch, Tables: Sequence[ArchiveNode]) -> NativeSketch:
    if not HasRepeats(Sketch):
        return Sketch
    try:
        return BindRelations(Sketch, SketchNode(Tables, Sketch).FieldsValue)
    except (TypeError, ValueError):
        return Sketch


# a later unsupported class cannot change a sketch table that already ended at its own boundary
def WithSketchRefs(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    if not any(
        HasLooseRefs(Sketch)
        or HasLooseShapes(Sketch, Model.features)
        or HasRepeats(Sketch)
        or HasPattern(Sketch, Archive)
        for Sketch in Model.sketches
    ) and not any(
        Feature.class_name in ("moCurveInFile_c", *KSettingClasses)
        for Feature in Model.features
    ):
        return Model
    NodesMut: dict[str, list[ArchiveNode]] = {
        "moCurveInFile_c": [],
        "sgCircleDim": [],
        "sgSketch": [],
        **{NameValue: [] for NameValue in KSettingClasses},
    }
    try:
        with Suppress(BodyUnsupported):
            _ = ReadNativeLink(
                Archive,
                Model.active_configuration_id,
                ReadSource=None,
                ObserveBody=PartialValue(KeepSketchMut, NodesMut),
            )
    except (KeyError, TypeError, ValueError):
        return Model
    Tables = NodesMut["sgSketch"]
    return Replace(
        Model,
        features=tuple(
            BindSettings(
                BindCurvePoints(Feature, NodesMut["moCurveInFile_c"]),
                Model.operations,
                NodesMut.get(Feature.class_name, []),
            )
            for Feature in Model.features
        ),
        sketches=tuple(
            BindPatterns(
                WithRelations(
                    WithShapes(
                        (
                            BindSketch(
                                Sketch,
                                Model,
                                Tables,
                                NodesMut["sgCircleDim"],
                            )
                            if HasLooseRefs(Sketch)
                            else Sketch
                        ),
                        Model,
                        Tables,
                    ),
                    Tables,
                ),
                Tables,
            )
            for Sketch in Model.sketches
        ),
    )
