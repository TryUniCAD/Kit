from collections.abc import Mapping, Sequence
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass


# an empty proof must bind each actual concrete scope rather than treating an absent row as an owner
def RequireOwner(NodeValue: object, ClassName: str) -> Mapping[str, object]:
    if not isinstance(NodeValue, ArchiveNode) or NodeValue.ClassValue != RuntimeClass(
        ClassName, 1
    ):
        raise ValueError("part property manager has an unexpected native owner")
    return NodeValue.FieldsValue


# actual file and cut list scopes must be empty before projecting literal text
def CheckEmptyProps(RootValue: ArchiveNode, *, AllowNoCutList: bool) -> str:
    FieldsValue = RootValue.FieldsValue
    StateValue = (FieldsValue["f0c"], FieldsValue["f08"], FieldsValue["f54"])
    RowsValue = CastValue(Sequence[Mapping[str, object]], FieldsValue["f20"])
    if StateValue == (-1, 0, 0) and not RowsValue:
        return "compatible_empty"
    if StateValue != (-1, 1, 0) or len(RowsValue) != 1 or RowsValue[0]["key"] != 0:
        raise ValueError("part property manager policy is outside the empty profile")
    Container = RequireOwner(RowsValue[0]["o"], "moCusPropContainer_c")
    FileValue = RequireOwner(Container["f08"], "moFilePropContainer_c")
    if (
        FileValue["f08"] is not None
        or FileValue["f10"] is not None
        or Container["f18"] is not None
        or Container["f20"] != 0
    ):
        raise ValueError("legacy part property manager has nonempty native scopes")
    if Container["f10"] is None and AllowNoCutList:
        return "empty_key_zero_file"
    CutValue = RequireOwner(Container["f10"], "moCutListPropContainer_c")
    if CutValue["f08"] or CutValue["f38"]:
        raise ValueError("legacy part property manager has nonempty native scopes")
    return "empty_key_zero_file_and_cut_list"
