from dataclasses import replace as ReplaceData

from pytest import raises as RaisesError

from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph


# parsed archive metadata must refuse contradictory tracking declarations before graph labels apply
def CheckTracking(Model: DocumentModel) -> None:
    Segment = Model.Segments[0]
    TrackedClass = next(
        Entry
        for Entry in Segment.Metadata.Classes
        if Entry.ClassGuid == "37106B65-FEB3-40E6-AD80-6C56DF2E7874"
    )
    for Changed in (
        ReplaceData(TrackedClass, SchemaVersion=1),
        ReplaceData(TrackedClass, BaseGuid="98542EB9-A4F2-4137-A808-DBB5B3CD6159"),
        ReplaceData(TrackedClass, ClassSpace="Unknown"),
    ):
        Metadata = ReplaceData(
            Segment.Metadata,
            Classes=tuple(
                Changed if Entry == TrackedClass else Entry
                for Entry in Segment.Metadata.Classes
            ),
        )
        Altered = ReplaceData(
            Model,
            Segments=(ReplaceData(Segment, Metadata=Metadata), *Model.Segments[1:]),
        )
        with RaisesError(
            ValueError, match="Unqualified saved Fusion tracking class profile"
        ):
            _ = BuildGraph(Altered)
