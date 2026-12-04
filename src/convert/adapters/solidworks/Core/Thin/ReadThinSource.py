from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Thin.ReadThinLine import ReadThinLine
from convert.adapters.solidworks.Core.Thin.ReadWallOwner import ReadWallOwner
from convert.adapters.solidworks.Core.Thin.ThinSource import ThinSource
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.Core.Common import FreezeMapping


# a complete typed source graph must establish one independent thin operation before public refinement
def ReadThinSource(Archive: SldprtArchive, ConfigId: int | None) -> ThinSource:
    LinkValue = ReadNativeLink(Archive, ConfigId, ReadSource=True)
    for Report in (
        LinkValue.ConfigValue.ReportValue,
        LinkValue.ResolvedValue.ReportValue,
    ):
        if (
            not Report.get("completed")
            or Report.get("missing_schemas")
            or Report.get("provisional_schemas")
        ):
            raise ValueError("thin intent requires complete source grammar")
    Nodes = IndexFeatures(LinkValue)
    Features = tuple(
        Value
        for Value in Nodes.values()
        if Value.ClassValue.NameValue == "moExtruThin_c"
    )
    Profiles = tuple(
        Value
        for Value in Nodes.values()
        if Value.ClassValue.NameValue == "moProfileFeature_c"
    )
    if (
        len(Features) != 1
        or len(Profiles) != 1
        or any(
            Value.ClassValue.NameValue == "moExtrusion_c" for Value in Nodes.values()
        )
    ):
        raise ValueError(
            "thin intent requires one terminal thin and one actual profile"
        )
    Feature, Profile = Features[0], Profiles[0]
    if ReadParents(Feature) != (Profile,):
        raise ValueError("thin parents do not alias the sole profile root")
    Fields = RequireNative(Feature.FieldsValue.get("f818"), "moEndSpec_c").FieldsValue
    if (
        any(
            Fields.get(FieldName) != Value
            for FieldName, Value in (("f08", 1), ("f88", 0), ("f0c", 0), ("f10", 0))
        )
        or type(Fields.get("f8c")) is not int
        or Fields["f8c"] not in (0, 1)
        or RequireNative(Fields.get("f140"), "moFromEndSpec_c").FieldsValue.get("t")
        != 0
    ):
        raise ValueError("thin axial extent is outside the measured blind domain")
    RawFields = RequireNative(
        Feature.FieldsValue.get("f868"), "moThinSpec_c"
    ).FieldsValue
    ModeValue = RawFields.get("f28")
    if (
        type(ModeValue) is not int
        or ModeValue not in (0, 1, 2)
        or any(
            RawFields.get(FieldName) != Value
            for FieldName, Value in (
                ("f2c", 0),
                ("f38", -2.0),
                ("f40", 0),
                ("f50", 0),
                ("f54", 0),
            )
        )
        or Feature.FieldsValue.get("n860") != 0
    ):
        raise ValueError("thin wall or ancillary state is outside the measured domain")
    if RequireScalar(RawFields.get("f30")) < 0:
        raise ValueError("thin retained cap thickness is negative")
    Depth = ReadDepthOwner(LinkValue, RequireNative(Fields.get("f18")))
    First = ReadWallOwner(RequireNative(RawFields.get("f08")), "f868.f08")
    Second = ReadWallOwner(RequireNative(RawFields.get("f10")), "f868.f10")
    LineValue = ReadThinLine(LinkValue, Profile)
    if (
        Depth.Dimension.FieldsValue.get("f68") != 0
        or len(
            {
                Depth.Parameter.IndexValue,
                First.ParameterValue.IndexValue,
                Second.ParameterValue.IndexValue,
                LineValue.LengthParameter.IndexValue,
            }
        )
        != 4
        or len(
            {
                Depth.Dimension.IndexValue,
                First.DimensionValue.IndexValue,
                Second.DimensionValue.IndexValue,
            }
        )
        != 3
    ):
        raise ValueError(
            "thin controls have unqualified driving state or aliased owners"
        )
    Frame = ReadPrismFrame(
        Profile, LinkValue.ConfigValue.RootValue, Nodes, FrontOnly=False
    )
    return ThinSource(
        LinkValue,
        Feature,
        Profile,
        Depth,
        First,
        Second,
        Frame,
        LineValue,
        ModeValue,
        bool(Fields["f8c"]),
        FreezeMapping(
            {
                FieldName: RawFields[FieldName]
                for FieldName in ("f2c", "f30", "f38", "f40", "f50", "f54")
            }
        ),
    )
