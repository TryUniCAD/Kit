from dataclasses import replace as Replace

from convert.Formats.Fusion.Topology.AsmEdge.AsmFields import (
    ReadAsmInt,
    ReadAsmPtr,
    RequireAsm,
)
from convert.Formats.Fusion.Topology.AsmEdge.AsmTable import (
    AsmRecord,
    AsmTable,
    KAsmToken,
)


# transform stage generic names remain fully typed without equating their component domain to feature object ids
def ReadMoveTerm(Table: AsmTable, Owner: int, Identity: int) -> AsmRecord:
    Value = RequireAsm(Table, Identity, "ATTRIB_CUSTOM-attrib", 17)
    Component = ReadAsmInt(Value, 15)
    Expected: tuple[KAsmToken, ...] = (
        (12, -1),
        (4, -1),
        (12, -1),
        (12, -1),
        (12, Owner),
        (7, "generic_tag_attrib_def"),
        (4, 3),
        (4, 3),
        (4, -1),
        (7, "generic_tag_attrib_def "),
        (4, 1),
        (4, 0),
        (7, ""),
        (4, 0),
        (4, 1),
        (4, Component),
        (4, 0),
    )
    if Value.Tokens != Expected or not 0 < Component <= 0x7FFFFFFF:
        raise ValueError("Unsupported Fusion Move nested generic name")
    return Value


# only six reciprocal face owned nested names may be separated from an immutable prism validation view
def ReadMoveNames(
    Table: AsmTable,
) -> tuple[AsmTable, tuple[tuple[int, int, int, tuple[KAsmToken, ...]], ...]]:
    Records = list(Table.Records)
    Evidence: list[tuple[int, int, int, tuple[KAsmToken, ...]]] = []
    for FaceId, FaceValue in enumerate(Table.Records):
        if FaceValue.Name != "face":
            continue
        HeadId = ReadAsmPtr(FaceValue, 0)
        Parent = RequireAsm(Table, HeadId, "ATTRIB_CUSTOM-attrib")
        ChildId = ReadAsmPtr(Parent, 0)
        Child = ReadMoveTerm(Table, HeadId, ChildId)
        Records[HeadId] = Replace(Parent, Tokens=((12, -1), *Parent.Tokens[1:]))
        Evidence.append((FaceId, HeadId, ChildId, Child.Tokens))
    if (
        len(Evidence) != 6
        or len({Value[1] for Value in Evidence}) != 6
        or len({Value[2] for Value in Evidence}) != 6
        or len({ReadAsmInt(Table.Records[Value[2]], 15) for Value in Evidence}) != 1
    ):
        raise ValueError("Fusion Move nested names are incomplete or mixed")
    return Replace(Table, Records=tuple(Records)), tuple(Evidence)
