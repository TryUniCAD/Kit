from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Native import NativeModel, NativeOperation
from convert.adapters.solidworks.Core.TypedResolved.Chamfers.BindChamfer import (
    ReadDistance,
    ReadProducer,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Shells.CapPick import CapPick


# only a shell with one removed boss end is bound because its other modes have no measured meaning
def BindShell(
    Operation: NativeOperation,
    Model: NativeModel,
    NodesValue: Mapping[int, ArchiveNode],
) -> NativeOperation:
    if Operation.kind != "shell":
        return Operation
    Fields = NodesValue[Operation.object_id].FieldsValue
    Removed = NativeRows(RequireNative(Fields["f828"], "suObList").FieldsValue["items"])
    if (
        Fields["f820"] != 0
        or Fields["f850"] is not None
        or len(Removed) != 1
        or any(
            NativeRows(RequireNative(Fields[KeyValue], "suObList").FieldsValue["items"])
            for KeyValue in ("f830", "f838")
        )
    ):
        return Operation
    FaceValue = RequireNative(
        RequireNative(Removed[0]["o"], "moCompFace_c").FieldsValue["entity"],
        "moFaceRef_c",
    )
    Surface = RequireNative(NativeRows(FaceValue.FieldsValue["f10"])[0]["f08"])
    EndNumber = Surface.FieldsValue.get("f38")
    if Surface.ClassValue.NameValue != "moEndFaceSurfIdRep_c" or EndNumber not in (
        0,
        1,
    ):
        return Operation
    Producer = ReadProducer(Surface)
    Bosses = [
        Value
        for Value in Model.operations
        if Value.object_id == Producer and Value.kind == "join"
    ]
    if len(Bosses) != 1:
        return Operation
    return ReplaceValue(
        Operation,
        length_mm=ReadDistance(Fields["f818"], "D1"),
        Cap=CapPick(Producer, Bosses[0].name, int(EndNumber)),
    )
