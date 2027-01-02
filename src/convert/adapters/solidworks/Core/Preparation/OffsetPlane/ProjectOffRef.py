from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffDrive import (
    ReadOffDrive,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.Records.RecordParameter import Parameter


# the plane selection identifies the original principal support while only the signed definition decides the direction
def ProjectOffRef(
    DocumentValue: CadDocument, Datum: FeatureStep
) -> tuple[FeatureStep, SupportPlane, Parameter]:
    Definition = Datum.definition
    if type(Definition) is not RefPlaneFeature:
        raise ValueError("SOLIDWORKS offset readback lacks its plane definition")
    Planes = DocumentValue.support_planes
    (Principal,) = (
        Plane for Plane in Planes if Plane.id == Definition.reference_plane_id
    )
    (Carrier,) = (Plane for Plane in Planes if Plane.id == Definition.support_plane_id)
    (ParentId,) = Datum.input_feature_ids
    (Parent,) = (
        Entry for Entry in DocumentValue.feature_timeline if Entry.id == ParentId
    )
    ParentKey = Principal.attributes.get("native_object_id")
    DatumKey = Carrier.attributes.get("native_object_id")
    SketchValue = DocumentValue.sketches[0]
    Display, Distance = ReadOffDrive(DocumentValue.parameters, Datum, "offset")
    Amount = RequireScalar(Definition.offset.value)
    if (
        Principal.attributes.get("principal") is not True
        or Carrier.attributes.get("principal") is not False
        or type(ParentKey) is not int
        or type(DatumKey) is not int
        or ParentKey == DatumKey
        or Parent.kind != FeatureKind.KReference
        or Parent.name != Principal.name
        or Parent.attributes.get("native_object_id") != ParentKey
        or Datum.attributes.get("native_object_id") != DatumKey
        or SketchValue.attributes.get("support_plane_native_id") != DatumKey
        or SketchValue.support_plane_id != Carrier.id
        or Carrier.offset_parameter_id != Distance.id
        or ReplaceValue(Definition.offset, value=abs(Amount)) != Display.value
    ):
        raise ValueError("SOLIDWORKS offset support and signed D1 disagree")
    Native = RequireScalar(Distance.value.value)
    Signed = ReplaceValue(Distance.value, value=-Native if Amount < 0 else Native)
    return (
        ReplaceValue(
            Datum,
            order=0,
            input_feature_ids=(),
            definition=ReplaceValue(Definition, offset=Signed),
            attributes=FreezeMapping(),
            provenance=None,
        ),
        ReplaceValue(Principal, attributes=FreezeMapping(), provenance=None),
        Distance,
    )
