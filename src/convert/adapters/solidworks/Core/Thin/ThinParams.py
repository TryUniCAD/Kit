from convert.adapters.solidworks.Core.Thin.ThinSource import ThinSource
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Records.RecordParameter import Parameter, ParameterValue


# public controls retain actual source identities and roles while cached values remain separate evidence
def MakeThinParams(Source: ThinSource) -> tuple[Parameter, ...]:
    FeatureId = NativeNodeId(Source.FeatureValue)
    ProfileId = NativeNodeId(Source.ProfileValue)
    Records = (
        (
            FeatureId,
            Source.DepthValue.Parameter,
            Source.DepthValue.Dimension,
            Source.DepthValue.DisplayValue,
            "f818.f18",
        ),
        (
            FeatureId,
            Source.FirstWall.ParameterValue,
            Source.FirstWall.DimensionValue,
            Source.FirstWall.DisplayValue,
            Source.FirstWall.SlotValue,
        ),
        (
            FeatureId,
            Source.SecondWall.ParameterValue,
            Source.SecondWall.DimensionValue,
            Source.SecondWall.DisplayValue,
            Source.SecondWall.SlotValue,
        ),
        (
            ProfileId,
            Source.LineValue.LengthParameter,
            Source.LineValue.DistanceValue,
            None,
            "pd_f80.dims.val_g2[0].f28",
        ),
    )
    Result: list[Parameter] = []
    for OwnerId, Param, Dimension, Display, SlotValue in Records:
        FieldName = ReadNativeName(Param)
        NativeValue = RequireScalar(Param.FieldsValue.get("f58"))
        Proof = {
            **NativeNodeSpan(Source.LinkValue, Param),
            "slot": SlotValue,
            "value_field": "f58",
            "dimension_object": Dimension.IndexValue,
            "internal_drive_state": Dimension.FieldsValue.get("f68"),
        }
        Result.append(
            Parameter(
                id=f"sldprt:parameter:{OwnerId}:{FieldName}",
                name=FieldName,
                value=ParameterValue(NativeValue * 1000, ValueKind.KLength, "mm"),
                role=ParameterRole.KDriving,
                owner_id=f"sldprt:feature:{OwnerId}",
                provenance=TypedProvenance(Proof, f"{OwnerId}:{Param.IndexValue}"),
                attributes=FreezeMapping(
                    {
                        "typed_archive_owner": Proof,
                        "native_value": NativeValue,
                        "native_unit": "m",
                        "native_dimension_id": Dimension.FieldsValue.get("f50"),
                        "native_display_cache_m": (
                            None
                            if Display is None
                            else RequireScalar(Display.FieldsValue.get("fad0"))
                        ),
                        "native_internal_driving_code": 0,
                        "native_api_activity_qualified": (
                            False if SlotValue == "f868.f10" else None
                        ),
                        "native_independent_edit_qualified": False,
                    }
                ),
            )
        )
    if len({Value.id for Value in Result}) != 4:
        raise ValueError("thin source parameter identities are ambiguous")
    return tuple(Result)
