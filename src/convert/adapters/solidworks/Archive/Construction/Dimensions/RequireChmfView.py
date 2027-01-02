from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadNodeName,
)


# chamfer display reuse requires the actual linked local distance factory
def RequireChmfView(
    OwnerValue: ArchiveNode, HandleValue: ArchiveNode, TextKind: int
) -> None:
    Dimension = ArchiveNode.RequireNode(HandleValue.FieldsValue.get("ff0"))
    Parameter = ArchiveNode.RequireNode(Dimension.FieldsValue.get("f28"))
    NameValue = ReadNodeName(Parameter)
    if (
        TextKind != 18
        or FieldInt(OwnerValue.FieldsValue, "f2b0") != 19000
        or FieldInt(OwnerValue.FieldsValue, "f8a0") != 10
        or HandleValue.ClassValue != RuntimeClass("moFeatureDimHandle_c", 1)
        or FieldInt(HandleValue.FieldsValue, "f4c") != 19000
        or any(
            HandleValue.FieldsValue[FieldName] is not None
            for FieldName in ("f58", "fe8", "f100")
        )
        or Dimension.ClassValue != RuntimeClass("ParallelPlaneDistanceDim_c", 1)
        or Parameter.ClassValue != RuntimeClass("moLengthParameter_c", 1)
        or Dimension.FieldsValue.get("owner") is not OwnerValue
        or Parameter.FieldsValue.get("owner") is not OwnerValue
        or Dimension.FieldsValue.get("retaining_handles") != (HandleValue,)
        or Dimension.FieldsValue.get("refcount") != 1
        or Parameter.FieldsValue.get("f20") != ""
        or NameValue
        not in (("D1", "D3") if OwnerValue.FieldsValue.get("f8c0") == 2 else ("D1",))
        or RequireScalar(Parameter.FieldsValue.get("f58")) <= 0
    ):
        raise ValueError("chamfer display requires its actual local mode driver")
