from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Bodies.FieldScope import FieldScope
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField
from convert.adapters.solidworks.Archive.Bodies.ReadScopeValue import ReadScopeValue
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# unknown array element semantics must stop admission instead of becoming a generic raw payload
def CheckPacked(
    ScopeValue: FieldScope,
    NodeValue: ArchiveNode,
    RuleValue: NativeField,
    ItemCount: int,
) -> None:
    IsPlainDisplay = NodeValue.ClassValue.NameValue == "moDisplayDim_c"
    if RuleValue.ModeValue == "Empty" and not IsPlainDisplay:
        if ItemCount:
            raise BodyUnsupported(
                "generic native array element grammar is unavailable for nonempty payloads"
            )
        return
    WidthValue = ReadScopeValue(ScopeValue, RuleValue.OtherName)
    if (
        RuleValue.ModeValue != "Double"
        or WidthValue != 8
        or RuleValue.TypeValue != "f64"
        or (
            IsPlainDisplay
            and (
                ItemCount != 1
                or RuleValue.NameValue != "data"
                or RuleValue.CountValue != "n"
            )
        )
        or NodeValue.ClassValue.NameValue
        not in (
            "moDisplayAngularDim_c",
            "moDisplayCircularPattCntDim_c",
            "moDisplayArcLengthDim_c",
            "moDisplayDim_c",
            "moDisplayDistanceDim_c",
            "moDisplayRadialDim_c",
        )
    ):
        raise BodyUnsupported(
            "packed native values require the proven ordinary display binary64 owner"
        )
