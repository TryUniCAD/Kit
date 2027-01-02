from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Records.FeatureSetting import FeatureSetting
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import (
    NativeNodeSpan,
)
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.Enums.EnumValues import ValueKind


# the part root holds an authored density only when no default was left in place
def ReadDensity(LinkValue: NativeLink) -> FeatureSetting | None:
    Holder = LinkValue.ConfigValue.RootValue.FieldsValue.get("f1420")
    if Holder is None:
        return None
    Material = RequireNative(Holder, "moMaterial_c")
    Parameter = RequireNative(Material.FieldsValue.get("f08"), "moDensityParameter_c")
    return FeatureSetting(
        NativeNodeSpan(LinkValue, Material),
        "Density",
        RequireScalar(Parameter.FieldsValue.get("f58")),
        ValueKind.QUANTITY,
        "kg/m3",
    )
