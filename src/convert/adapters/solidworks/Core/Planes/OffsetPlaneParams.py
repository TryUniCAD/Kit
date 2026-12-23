from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Planes.OffsetPlaneSource import OffsetSource
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Records.RecordParameter import Parameter, ParameterValue


# actual parameter labels remain public identities only after structural source ownership is established
def MakeOffsetParam(Source: OffsetSource) -> Parameter:
    Owner = NativeNodeId(Source.FeatureValue)
    FieldName = ReadNativeName(Source.ParameterValue)
    Proof = {
        **NativeNodeSpan(Source.LinkValue, Source.ParameterValue),
        "slot": "f6f8.f98.f850[0].o.ff0.f28",
        "value_field": "f58",
        "dimension_object": Source.DimensionValue.IndexValue,
        "dimension_id": Source.DimensionValue.FieldsValue["f50"],
        "internal_drive_state": Source.DimensionValue.FieldsValue["f68"],
    }
    return Parameter(
        f"sldprt:parameter:{Owner}:{FieldName}",
        FieldName,
        ParameterValue(
            RequireScalar(Source.ParameterValue.FieldsValue.get("f58")) * 1000,
            ValueKind.KLength,
            "mm",
        ),
        role=ParameterRole.KDriving,
        owner_id=f"sldprt:feature:{Owner}",
        provenance=TypedProvenance(
            Proof, f"{Owner}:{Source.ParameterValue.IndexValue}"
        ),
        attributes=FreezeMapping(
            {
                "typed_archive_owner": Proof,
                "native_value": Source.ParameterValue.FieldsValue["f58"],
                "native_unit": "m",
                "native_internal_driving_code": 0,
                "native_dimension_id": Source.DimensionValue.FieldsValue["f50"],
                "native_display_cache_m": Source.DisplayValue.FieldsValue.get("fad0"),
                "native_independent_edit_qualified": False,
            }
        ),
    )
