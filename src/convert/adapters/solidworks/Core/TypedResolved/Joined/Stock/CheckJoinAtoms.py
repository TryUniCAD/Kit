from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# single body membership requires a real shared object rather than a matching numeric identifier alone
def JoinMember(Feature: ArchiveNode, Field: str, ClassName: str) -> ArchiveNode:
    Members = NativeRecord(Feature.FieldsValue.get(Field))
    if FieldInt(Members, "n") != 1:
        raise ValueError("joined body history requires exactly one member per role")
    (Entry,) = NativeRows(Members.get("items"))
    return RequireNative(Entry.get("o"), ClassName)


# the consumed plate must remain the selected input while only the raised result remains live
def CheckJoinAtoms(
    PartValue: ArchiveNode, First: ArchiveNode, Second: ArchiveNode
) -> None:
    Manager = NativeRecord(PartValue.FieldsValue.get("fd88"))
    Plate, Raised = (
        RequireNative(Entry.get("o"), "moAtom_c")
        for Entry in NativeRows(Manager.get("atoms"))
    )
    PlateId = FieldInt(Plate.FieldsValue, "f140")
    if (
        PlateId <= 0
        or FieldInt(Raised.FieldsValue, "f140") != PlateId + 1
        or FieldInt(Manager, "f260") != PlateId + 1
        or FieldInt(Manager, "n6c") != 2
        or JoinMember(Second, "f530", "moAtom_c") is not Plate
    ):
        raise ValueError("joined boss does not consume the managed plate")
    for Feature, Output, Consumed in ((First, Plate, 1), (Second, Raised, 0)):
        Fields = Output.FieldsValue
        if (
            JoinMember(Feature, "f528", "moAtom_c") is not Output
            or FieldInt(Feature.FieldsValue, "f544") != 1
            or FieldInt(Fields, "f12c") != NativeNodeId(Feature)
            or FieldInt(Fields, "f130") != NativeNodeId(Feature)
            or FieldInt(Fields, "f144") != Consumed
        ):
            raise ValueError("joined stock result disagrees with its producing feature")
    Wrapper = JoinMember(Second, "f548", "moCompSolidBody_c")
    (Selected,) = NativeRows(Wrapper.FieldsValue.get("refs"))
    if (
        FieldInt(Wrapper.FieldsValue, "f108") != NativeNodeId(First)
        or FieldInt(Selected, "v") != PlateId
    ):
        raise ValueError("joined boss must select the actual first result")
