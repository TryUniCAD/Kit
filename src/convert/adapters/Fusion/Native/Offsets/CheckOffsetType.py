from convert.adapters.Fusion.Native.Graph.ReadNames import ReadNames
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.DocumentCodec.Records.NativeAuxiliary import (
    KAuxiliarySchemas,
)
from convert.Formats.Fusion.MetaIndex import SegmentKind


# exact schema versions and complete member framing precede all offset semantics without admitting unknown stream tails
def CheckOffsetType(Model: DocumentModel) -> None:
    Schemas = {Value.Value.ClassGuid.upper(): Value for Value in ReadNames()}
    Auxiliary = {Value.ClassGuid.upper(): Value for Value in KAuxiliarySchemas}
    for Segment in Model.Segments:
        if Segment.BulkSlack:
            raise ValueError(
                "Native Offset strict projection retains unqualified bulk stream slack"
            )
        if any(
            Group.Opaque is not None
            for Record in Segment.Records
            for Group in Record.Groups
        ):
            raise ValueError(
                "Native Offset retains unqualified opaque semantic members"
            )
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
                        "Native Offset auxiliary schema is not the documented empty browser class"
                    )
                continue
            if (
                Entry.SchemaVersion != Schema.Value.SchemaVersion
                or Entry.ClassSpace != Schema.ClassSpace
                or Entry.BaseGuid.upper() != Schema.Value.BaseGuid.upper()
            ):
                raise ValueError(
                    "Native Offset schema is outside its exact documented version"
                )
