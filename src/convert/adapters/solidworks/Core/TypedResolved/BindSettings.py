from collections.abc import Mapping, Sequence
from dataclasses import replace as Replace
from math import isclose as IsClose
from math import tau as TurnRadians

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import NativeFeature, NativeOperation
from convert.adapters.solidworks.Core.Records.FeatureSetting import FeatureSetting
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.Enums.EnumValues import ValueKind

# each owner names its choice the field that stores it and every number that means on
KChoiceFields = {
    "moICE_c": ("MergeResult", "f128", (1,)),
    "moMirrorSolid_c": ("MergeResult", "f9c0", (-1, 1)),
    "moSplit_c": ("ConsumeBodies", "f918", (1,)),
}

# the first boss has no body to join so only later bosses and these owners hold a choice
KSettingClasses = (*KChoiceFields, "moSweepCut_c", "moSweep_c")


# the loader keeps the twist in radians and in turns so both copies must agree
def ReadTwist(FieldsValue: Mapping[str, object]) -> float:
    TypeValue = FieldsValue.get("f820_278")
    Radians = RequireScalar(FieldsValue.get("f820_280"))
    Turns = RequireScalar(FieldsValue.get("f820_288"))
    HasSize = isinstance(FieldsValue.get("fbe8"), ArchiveNode)
    if (
        TypeValue not in (0, 8)
        or HasSize != (TypeValue == 8)
        or (TypeValue == 0 and Radians != 0)
        or not IsClose(Radians, Turns * TurnRadians, rel_tol=1e-9, abs_tol=1e-9)
    ):
        raise ValueError("the saved sweep twist is not a proven constant twist")
    return Radians


# a choice is stored by the owner itself except for a boss whose end record holds it
def ReadSetting(NodeValue: ArchiveNode, StreamName: str) -> FeatureSetting:
    ClassName, SourceValue = NodeValue.ClassValue.NameValue, NodeValue
    if ClassName == "moICE_c":
        SourceValue = RequireNative(NodeValue.FieldsValue.get("f818"), "moEndSpec_c")
    OwnerValue = {
        "stream": StreamName,
        "offset": SourceValue.StartOffset,
        "end": SourceValue.EndOffset,
    }
    if ClassName not in KChoiceFields:
        return FeatureSetting(
            OwnerValue,
            "TwistAngle",
            ReadTwist(SourceValue.FieldsValue),
            ValueKind.ANGLE,
            "rad",
        )
    NameValue, FieldName, OnValues = KChoiceFields[ClassName]
    ChoiceValue = SourceValue.FieldsValue.get(FieldName)
    if type(ChoiceValue) is not int or ChoiceValue not in (0, *OnValues):
        raise ValueError("a saved feature choice must be off or on")
    return FeatureSetting(
        OwnerValue, NameValue, int(ChoiceValue != 0), ValueKind.INTEGER
    )


# cuts store the merge number too but it has no meaning without an added solid
def BindSettings(
    Feature: NativeFeature,
    Operations: Sequence[NativeOperation],
    Owners: Sequence[ArchiveNode],
) -> NativeFeature:
    if Feature.class_name not in KSettingClasses or (
        Feature.class_name == "moICE_c"
        and [
            Operation.kind
            for Operation in Operations
            if Operation.object_id == Feature.object_id
        ]
        != ["join"]
    ):
        return Feature
    try:
        (NodeValue,) = (
            Owner
            for Owner in Owners
            if Owner.EndOffset is not None and NativeNodeId(Owner) == Feature.object_id
        )
        return Replace(Feature, Setting=ReadSetting(NodeValue, Feature.native_stream))
    except (TypeError, ValueError):
        return Feature
