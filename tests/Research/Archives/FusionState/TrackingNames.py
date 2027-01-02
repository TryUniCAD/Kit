from dataclasses import replace as ReplaceData

from pytest import raises as RaisesError

from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph


# saved archive labels must refuse opaque and contradictory recipe schemas before ownership inspection
def CheckNameGuards(Model: DocumentModel) -> None:
    Segment = Model.Segments[0]
    for GuidValue in (
        "96CBEA21-17E0-4BCB-BA77-04EA87B47934",
        "FF415D89-A1DB-44AC-B824-E9A772B86ED4",
    ):
        Schema = next(
            Entry for Entry in Segment.Profile.Classes if Entry.ClassGuid == GuidValue
        )
        for Changed in (
            ReplaceData(Schema, IsOpaque=True),
            ReplaceData(Schema, IsValue=True),
            ReplaceData(Schema, BaseGuid=""),
            ReplaceData(Schema, SchemaVersion=Schema.SchemaVersion + 1),
        ):
            Profile = ReplaceData(
                Segment.Profile,
                Classes=tuple(
                    Changed if Entry == Schema else Entry
                    for Entry in Segment.Profile.Classes
                ),
            )
            Altered = ReplaceData(
                Model,
                Segments=(ReplaceData(Segment, Profile=Profile), *Model.Segments[1:]),
            )
            with RaisesError(
                ValueError, match=f"Unknown native Fusion entity class {GuidValue}"
            ):
                _ = BuildGraph(Altered)
