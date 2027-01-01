from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.OffsetOwner import (
    OffsetOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Records.RecordParameter import Parameter


# each feature owns a separate first dimension and its native metre value must agree with the linked parameter
def BindOffDriver(
    Driver: Parameter, NativeId: int, Source: NativeDimension
) -> Parameter:
    Native = Source.native_value
    Typed = Source.TypedOwner
    if (
        Source.name != "D1"
        or Driver.name != Source.name
        or Driver.id != f"sldprt:parameter:{NativeId}:{Source.name}"
        or Driver.owner_id != f"sldprt:feature:{NativeId}"
        or Driver.role != ParameterRole.KDriving
        or Driver.expression is not None
        or Driver.value.kind != ValueKind.KLength
        or Driver.value.unit != "mm"
        or Native is None
        or Source.value_mm != Native / 0.001
        or Driver.attributes.get("native_value") != Native
        or Driver.attributes.get("dimension_kind") != Source.kind
        or not Typed
    ):
        raise ValueError("unresolved generated offset dimension")
    Attributes = FreezeMapping(
        {
            **Driver.attributes,
            "source_text": Source.source_text,
            "native_role": "driving",
            "native_unit": "m",
            "typed_archive_owner": Typed,
        }
    )
    return ReplaceValue(
        Driver,
        value=ReplaceValue(Driver.value, value=Native / 0.001),
        provenance=TypedProvenance(Typed, f"{NativeId}:{Source.name}"),
        attributes=Attributes,
    )


# a radial constraint cannot supply the plane distance or the forward end even if their magnitudes match
def BindOffParams(
    Values: tuple[Parameter, ...], Owner: OffsetOwner
) -> tuple[Parameter, ...]:
    Sources = (
        (NativeNodeId(Owner.PlaneValue), Owner.DistanceValue.DepthValue),
        (NativeNodeId(Owner.BossValue.ProfileValue), Owner.RadialValue.DepthValue),
        (
            NativeNodeId(Owner.BossValue.NodeValue),
            Owner.BossValue.DepthValue.DepthValue,
        ),
    )
    ByOwner = {Driver.owner_id: Driver for Driver in Values}
    if len(Values) != 3 or len(ByOwner) != 3:
        raise ValueError("generated offset part requires three distinct drivers")
    return tuple(
        BindOffDriver(ByOwner[f"sldprt:feature:{NativeId}"], NativeId, Source)
        for NativeId, Source in Sources
    )
