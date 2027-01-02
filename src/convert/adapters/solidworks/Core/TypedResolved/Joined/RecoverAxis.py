from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadDatumFrame import (
    ReadDatumFrame,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.ReadPlane import ReadVector
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRef import (
    CheckPrismRef,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection, SelectPathElem
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# the outer plane snapshot can retain the right normal while the inner component selects a different part
def AxisDatum(
    RootValue: ArchiveNode,
    Features: Mapping[int, ArchiveNode],
    Wrapper: object,
    Expected: int,
) -> SupportPlane:
    PickValue = RequireNative(Wrapper, "moPlaneRef_w")
    Reference = RequireNative(PickValue.FieldsValue["f58"], "moCompRefPlane_c")
    CheckPrismRef(Reference)
    Fields = Reference.FieldsValue
    Component = RequireNative(Fields["f58"], "moUnitComponent_c")
    PlaneId = FieldInt(NativeRecord(Fields["ff0"]), "f00")
    Datum = RequireNative(Features.get(PlaneId), "moRefPlane_c")
    Frame, Direction = ReadDatumFrame(Datum)
    if (
        Direction != Expected
        or FieldInt(Fields, "f100") != Direction
        or Fields.get("ff8") is not None
        or Component.FieldsValue.get("owner") is not RootValue
        or Component.FieldsValue.get("has_ext") != 0
    ):
        raise ValueError(
            "axis must select the local Top and Right principal planes in order"
        )
    Placement = Transform(
        SpaceVector(*(Value / 0.001 for Value in Frame.OriginValue)),
        SpaceVector(*Frame.AxisU),
        SpaceVector(*Frame.AxisV),
        SpaceVector(*Frame.NormalValue),
    )
    return SupportPlane(f"sldprt:plane:{PlaneId}", ReadNativeName(Datum), Placement)


# endpoints are ordered model coordinates in metres and the design retains the finite interval in millimetres
def HingePoint(PointValue: object) -> SpaceVector:
    return SpaceVector(*(Value / 0.001 for Value in ReadVector(PointValue)))


# a reference axis adds two ordered selections without taking ownership of the raised solid
def RecoverAxis(Design: CadDocument, Linked: NativeLink) -> CadDocument:
    Hinge = RequireNative(Linked.ResolvedValue.RootsValue[-1], "moRefAxis_c")
    AxisData = RequireNative(Hinge.FieldsValue["f700"], "moPlaneInterAxisData_c")
    PartValue = RequireNative(Linked.ConfigValue.RootValue, "moPart_c")
    Features = IndexFeatures(Linked)
    Upper = AxisDatum(PartValue, Features, AxisData.FieldsValue["f80"], 2)
    Right = AxisDatum(PartValue, Features, AxisData.FieldsValue["f88"], 1)
    OwnerId = f"sldprt:feature:{NativeNodeId(Hinge)}"
    First, Second = tuple(
        Selection(
            f"{OwnerId}:plane:{Index}",
            Plane.name,
            (SelectPathElem("support_plane", Plane.id),),
        )
        for Index, Plane in enumerate((Upper, Right))
    )
    Definition = PlaneAxis(
        First.id,
        Second.id,
        HingePoint(AxisData.FieldsValue["f18"]),
        HingePoint(AxisData.FieldsValue["f30"]),
    )
    AxisStep = FeatureStep(
        OwnerId,
        ReadNativeName(Hinge),
        FeatureKind.KReference,
        len(Design.feature_timeline),
        selection_ids=(First.id, Second.id),
        definition=Definition,
    )
    return ReplaceValue(
        Design,
        support_planes=(*Design.support_planes, Upper, Right),
        selections=(First, Second),
        feature_timeline=(*Design.feature_timeline, AxisStep),
    )
