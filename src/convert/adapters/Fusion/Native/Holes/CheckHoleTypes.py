from convert.adapters.Fusion.Native.Graph.ReadNames import ReadNames
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.DocumentCodec.Records.NativeAuxiliary import (
    KAuxiliarySchemas,
)
from convert.Formats.Fusion.MetaIndex import SegmentKind


# strict hole semantics cannot accept unknown schemas opaque members or unexplained bulk tail bytes
def CheckHoleTypes(Model: DocumentModel) -> None:
    Schemas = {Value.Value.ClassGuid.upper(): Value for Value in ReadNames()}
    Auxiliary = {Value.ClassGuid.upper(): Value for Value in KAuxiliarySchemas}
    for Segment in Model.Segments:
        if Segment.BulkSlack:
            raise ValueError(
                "Native Hole strict projection retains unqualified bulk stream slack"
            )
        if any(
            Group.Opaque is not None
            for Record in Segment.Records
            for Group in Record.Groups
        ):
            raise ValueError("Native Hole retains unqualified opaque semantic members")
        for Entry in Segment.Metadata.Classes:
            Schema = Schemas.get(Entry.ClassGuid.upper())
            if Schema is None:
                Extra = Auxiliary.get(Entry.ClassGuid.upper())
                if (
                    Segment.Metadata.Header.Segment is not SegmentKind.KBrowser
                    or Extra is None
                    or Entry.ClassSpace != "Fusion"
                    or Entry.SchemaVersion != Extra.SchemaVersion
                    or Entry.BaseGuid.upper() != Extra.BaseGuid.upper()
                ):
                    raise ValueError(
                        "Native Hole auxiliary schema is not the documented browser class"
                    )
                continue
            if (
                Entry.SchemaVersion != Schema.Value.SchemaVersion
                or Entry.ClassSpace != Schema.ClassSpace
                or Entry.BaseGuid.upper() != Schema.Value.BaseGuid.upper()
            ):
                raise ValueError(
                    "Native Hole schema differs from the exact documented version"
                )
