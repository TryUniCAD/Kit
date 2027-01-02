from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadAnnTargets import ReadAnnTargets
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Ring.ReadRingMember import (
    ReadRingMember,
)
from convert.adapters.solidworks.Core.TypedResolved.Ring.RingMillimetres import (
    RingMillimetres,
)
from interchange.Enums.EnumValues import ValueKind
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter, ParameterValue


# the named displays must resolve through distinct active radial drivers to their own generated arcs
def ReadRingLength(
    SketchValue: ArchiveNode, SketchId: str, Center: PlaneVector
) -> tuple[Parameter, Parameter]:
    Dimensions = NativeRecord(SketchValue.FieldsValue.get("dims"))
    Values = NativeRows(Dimensions.get("val_g1"))
    Drivers = tuple(RequireNative(Entry.get("d"), "sgCircleDim") for Entry in Values)
    Lengths = tuple(
        RequireScalar(
            RequireNative(
                Driver.FieldsValue.get("f28"), "moLengthParameter_c"
            ).FieldsValue.get("f58")
        )
        for Driver in Drivers
    )
    Outer, Inner = Lengths
    if not 1e-8 < Inner < Outer:
        raise ValueError("the generated ring requires two ordered concentric radii")
    Circles = tuple(
        ReadRingMember(SketchValue, Center, Index, Length)
        for Index, Length in enumerate(Lengths)
    )
    Targets = ReadAnnTargets(SketchValue, Circles)
    Parameters: list[Parameter] = []
    for (Label, (Driver, _, Entity)), Expected, Circle, Length in zip(
        Targets.items(), Drivers, Circles, Lengths, strict=True
    ):
        if Driver is not Expected or Entity is not Circle:
            raise ValueError("the generated ring has inconsistent driver ownership")
        Parameters.append(
            Parameter(
                f"sldprt:parameter:{Driver.FieldsValue['f50']}",
                Label,
                ParameterValue(RingMillimetres(Length), ValueKind.KLength, "mm"),
                owner_id=SketchId,
            )
        )
    First, Second = Parameters
    return First, Second
