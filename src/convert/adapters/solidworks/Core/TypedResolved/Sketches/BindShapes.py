import struct as Struct
from collections.abc import Mapping, Sequence
from dataclasses import replace as Replace
from itertools import chain as ChainValues

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import (
    NativeFeature,
    NativeProfile,
    NativeSketch,
)
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindOuterPoint import (
    ReadMetres,
)

# saved curve tables follow the point table in this order
KCurveTables = (
    ("lines", "line"),
    ("arcs", "arc"),
    ("parabolas", "parabola"),
    ("planes", "plane"),
)

# the loader sets this bit on helper curves that the sketch does not show
KHelperFlag = 1


# a rectangle guessed from four corners is kept only when saved lines join every corner pair
def HasEdges(
    Profile: NativeProfile,
    Markers: Sequence[NativeMarker],
    Pairs: Sequence[tuple[int, int]],
) -> bool:
    XFirst, YFirst, XSecond, YSecond = Profile.coordinates
    Corners = (
        (XFirst, YFirst),
        (XSecond, YFirst),
        (XSecond, YSecond),
        (XFirst, YSecond),
    )
    SavedEdges = {
        frozenset((Markers[Start].coordinates_mm, Markers[EndValue].coordinates_mm))
        for Start, EndValue in Pairs
        if 0 <= min(Start, EndValue) and max(Start, EndValue) < len(Markers)
    }
    return all(
        frozenset((Corner, Corners[Index - 1])) in SavedEdges
        for Index, Corner in enumerate(Corners)
    )


# the fixed eccentricity after both saved slots marks a parabola record
def IsParabola(Marker: NativeMarker) -> bool:
    return (
        Marker.endpoint_indices is not None
        and len(Marker.data) >= 112
        and Struct.unpack_from("<d", Marker.data, 96)[0] == 1.0
    )


# only a guessed rectangle a parabola or a spatial sketch needs its decoded tables
def HasLooseShapes(Sketch: NativeSketch, Features: Sequence[NativeFeature]) -> bool:
    Pairs = [
        Marker.endpoint_indices
        for Marker in Sketch.markers
        if Marker.semantic == "line" and Marker.endpoint_indices is not None
    ]
    return (
        any(
            Profile.kind == "rectangle" and not HasEdges(Profile, Sketch.markers, Pairs)
            for Profile in Sketch.profiles
        )
        or any(IsParabola(Marker) for Marker in Sketch.markers)
        or any(
            Feature.object_id == Sketch.object_id
            and Feature.class_name == "mo3DProfileFeature_c"
            for Feature in Features
        )
    )


# markers may use a table only when every slot names the same entity and ends in both
def ReadCurves(
    Sketch: NativeSketch, Fields: Mapping[str, object], PointCount: int
) -> tuple[tuple[str, Mapping[str, object]], ...]:
    Curves = tuple(
        ChainValues.from_iterable(
            (
                (NameValue, NativeRecord(RowValue.get(NameValue)))
                for RowValue in NativeRows(Fields.get(TableName) or ())
            )
            for TableName, NameValue in KCurveTables
        )
    )
    if len(Sketch.markers) != PointCount + len(Curves) or any(
        Marker.object_index not in (None, CurveValue.get("f0c"))
        or NameValue != "plane"
        and Marker.endpoint_indices
        != (CurveValue.get("fc8_s"), CurveValue.get("fcc_s"))
        for Marker, (NameValue, CurveValue) in zip(Sketch.markers[PointCount:], Curves)
    ):
        raise ValueError("the sketch markers do not follow the decoded tables")
    return Curves


# spatial points keep all three saved coordinates in metres
def BindSpatial(
    Sketch: NativeSketch,
    Points: Sequence[Mapping[str, object]],
    Curves: Sequence[tuple[str, Mapping[str, object]]],
) -> NativeSketch:
    Metres = [
        (
            *ReadMetres(PointValue),
            RequireScalar(NativeRecord(PointValue.get("pos")).get("z")),
        )
        for PointValue in Points
    ]
    Markers = [
        Replace(
            Marker,
            semantic="point",
            endpoint_indices=None,
            coordinates_mm=None,
            SpatialSlot=SlotIndex,
            SpatialMetres=Metres[SlotIndex],
        )
        for SlotIndex, Marker in enumerate(Sketch.markers[: len(Points)])
    ]
    for Marker, (NameValue, CurveValue) in zip(Sketch.markers[len(Points) :], Curves):
        if NameValue == "plane":
            Markers.append(Replace(Marker, semantic="plane", endpoint_indices=None))
            continue
        StateFlags = CurveValue.get("f54")
        if (
            NameValue != "line"
            or Marker.endpoint_indices is None
            or not isinstance(StateFlags, int)
        ):
            raise ValueError("the spatial sketch holds an unsupported curve")
        if StateFlags & KHelperFlag:
            Markers.append(Replace(Marker, semantic="helper", endpoint_indices=None))
            continue
        Start, EndValue = Marker.endpoint_indices
        if min(Start, EndValue) < 0 or max(Start, EndValue) >= len(Metres):
            raise ValueError("the spatial line ends outside its point table")
        Markers.append(Replace(Marker, SpatialEnds=(Metres[Start], Metres[EndValue])))
    return Replace(Sketch, markers=tuple(Markers), profiles=())


# complete tables decide which guessed shapes exist and which curves are parabolas
def BindShapes(Sketch: NativeSketch, Fields: Mapping[str, object]) -> NativeSketch:
    Points = [
        NativeRecord(RowValue.get("point"))
        for RowValue in NativeRows(Fields.get("points"))
    ]
    Curves = ReadCurves(Sketch, Fields, len(Points))
    Spatial = ["z" in NativeRecord(PointValue.get("pos")) for PointValue in Points]
    if all(Spatial):
        return BindSpatial(Sketch, Points, Curves)
    if any(Spatial):
        raise ValueError("the sketch mixes planar and spatial points")
    Pairs = [
        Marker.endpoint_indices
        for Marker, (NameValue, _) in zip(Sketch.markers[len(Points) :], Curves)
        if NameValue == "line" and Marker.endpoint_indices is not None
    ]
    return Replace(
        Sketch,
        markers=(
            *Sketch.markers[: len(Points)],
            *(
                (
                    Replace(Marker, semantic=NameValue)
                    if NameValue == "parabola"
                    else Marker
                )
                for Marker, (NameValue, _) in zip(Sketch.markers[len(Points) :], Curves)
            ),
        ),
        profiles=tuple(
            Profile
            for Profile in Sketch.profiles
            if Profile.kind != "rectangle" or HasEdges(Profile, Sketch.markers, Pairs)
        ),
    )
