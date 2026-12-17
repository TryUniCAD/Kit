from dataclasses import replace as Replace

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.AxisHeader.AxisHeaderLogs import AxisHeaderLogs
from convert.adapters.solidworks.Core.AxisHeader.HeaderAxisMarker import BindAxisMarker
from convert.adapters.solidworks.Core.Native import NativeFeature, NativeModel


# the selected model header can corroborate an axis when its producer omits a surface stamp
def BindAxisSources(
    Model: NativeModel, Archive: SldprtArchive, Resolved: bytes, Stream: str
) -> NativeModel:
    HeaderStream = Stream.removesuffix("-ResolvedFeatures") + "-ModelHeader"
    HeaderData = Archive.get(HeaderStream)
    if not HeaderData:
        return Model
    Sketches = [Sketch for Sketch in Model.sketches if Sketch.native_stream == Stream]
    if not any(
        Marker.ProxyAxis is not None and Marker.AxisSource is None
        for Sketch in Sketches
        for Marker in Sketch.markers
    ):
        return Model
    Anchors: dict[bytes, set[int]] = {}
    for Sketch in Sketches:
        for Marker in Sketch.markers:
            if Marker.AxisSource is not None:
                Producer, _, _, Offset, _ = Marker.AxisSource
                Anchors.setdefault(Resolved[Offset : Offset + 4], set()).add(Producer)
    if not Anchors or not (Creations := AxisHeaderLogs(HeaderData)):
        return Model
    Owners: dict[int, list[NativeFeature]] = {}
    for Feature in Model.features:
        if Feature.native_stream == Stream:
            Owners.setdefault(Feature.object_id, []).append(Feature)
    return Replace(
        Model,
        sketches=tuple(
            (
                Replace(
                    Sketch,
                    markers=tuple(
                        BindAxisMarker(
                            Marker,
                            Sketch.native_offset,
                            Owners,
                            Anchors,
                            Creations,
                            HeaderStream,
                        )
                        for Marker in Sketch.markers
                    ),
                )
                if Sketch.native_stream == Stream
                else Sketch
            )
            for Sketch in Model.sketches
        ),
    )
