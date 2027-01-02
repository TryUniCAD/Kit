from collections.abc import Sequence
from dataclasses import replace as Replace

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Records.CurvePoints import CurvePoints
from convert.adapters.solidworks.Core.Native import NativeFeature
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows


# a point curve names its feature and lists every entered point in metres
def BindCurvePoints(
    Feature: NativeFeature, Curves: Sequence[ArchiveNode]
) -> NativeFeature:
    if Feature.class_name != "moCurveInFile_c":
        return Feature
    Matches = [
        NodeValue
        for NodeValue in Curves
        if NodeValue.EndOffset is not None
        and NodeValue.FieldsValue.get("f08") == Feature.object_id
    ]
    if len(Matches) != 1:
        return Feature
    try:
        Points = [
            NativeRecord(RowValue.get("point"))
            for RowValue in NativeRows(Matches[0].FieldsValue.get("points"))
        ]
        Metres = tuple(
            (
                RequireScalar(PointValue.get("x")),
                RequireScalar(PointValue.get("y")),
                RequireScalar(PointValue.get("z")),
            )
            for PointValue in Points
        )
    except (TypeError, ValueError):
        return Feature
    return Replace(
        Feature,
        EnteredPoints=CurvePoints(
            {
                "stream": Feature.native_stream,
                "offset": Matches[0].StartOffset,
                "end": Matches[0].EndOffset,
            },
            Metres,
        ),
    )
