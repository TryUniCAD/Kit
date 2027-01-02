from dataclasses import replace as ReplaceValue

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.JoinedBody import (
    JoinedBody,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange import frozen_mapping as FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordDiagnostic import Diagnostic
from interchange.Records.RecordSource import CadSource


# saved documents and independent stocks must keep their existing readers even with two extrusion roots
def FindJoined(Archive: SldprtArchive, Model: NativeModel) -> NativeLink | None:
    if (
        Model.active_configuration_id != 0
        or len(Model.sketches) != 2
        or any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
    ):
        return None
    try:
        Linked = ReadNativeLink(Archive, 0, ReadSource=None)
        Roots = Linked.ResolvedValue.RootsValue
        if Linked.SavedSource or len(Roots) not in (21, 22):
            return None
        if len(Roots) == 22:
            _ = RequireNative(Roots[21], "moRefAxis_c")
        _ = RequireNative(Roots[18], "moExtrusion_c")
        LastBoss = RequireNative(Roots[20], "moICE_c")
        if LastBoss.FieldsValue.get("has_f530") != 1:
            return None
        return Linked
    except (IndexError, KeyError, TypeError, ValueError, ArithmeticError):
        return None


# the ledge and upper boss share one shell and one history result with no partition payload
def JoinedSolid(
    Design: CadDocument, Plate: ThroughStock, Raised: ThroughStock
) -> CadDocument:
    (Result,) = Design.bodies
    Shape, Counts, Centre = JoinedBody(Result.id, Plate, Raised)
    if Shape.validate(frozenset((Result.id,))):
        raise ValueError("invalid joined body topology")
    Attributes = FreezeMapping(
        {
            **Result.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Final = ReplaceValue(Result, topology=Counts, attributes=Attributes)
    return ReplaceValue(Design, bodies=(Final,), brep=Shape)


# failure to reproduce a generated join cannot leave an apparently editable or solved fallback body
def ReadJoinedPart(
    Archive: SldprtArchive,
    Model: NativeModel,
    Source: CadSource,
    Configs: tuple[Configuration, ...],
    Settings: ReadOptions,
) -> CadDocument | None:
    Linked = FindJoined(Archive, Model)
    if Linked is None:
        return None
    from convert.adapters.solidworks.Core.TypedResolved.Joined.ProveJoined import (
        ProveJoined,
    )

    try:
        Design, Plate, Raised = ProveJoined(Archive, Model, Linked, Source)
        Properties = FreezeMapping(
            {
                **Design.metadata,
                "adapter": Source.format_id,
                "file_id": Archive.file_id,
                "stream_names": tuple(Record.name for Record in Archive.records),
                "native_class_names": tuple(
                    dict.fromkeys(ClassValue.name for ClassValue in Model.classes)
                ),
                "native_feature_count": len(Model.features),
                "native_name_record_count": len(Model.names),
                "native_scalar_count": len(Model.scalars),
            }
        )
        Bound = ReplaceValue(Design, metadata=Properties, configurations=Configs)
        if Settings.extract_raw_brep and Settings.include_brep:
            if Settings.strict:
                raise ValueError("SLDPRT contains no readable Parasolid payload")
            return Bound
        Output = JoinedSolid(Bound, Plate, Raised) if Settings.include_brep else Bound
        Output.assert_valid()
        return Output
    except (IndexError, KeyError, TypeError, ArithmeticError, ValueError) as ErrorInfo:
        Message = f"Generated joined boss has no proven design or solid ({ErrorInfo})"
        if Settings.strict:
            raise SldprtFormatError(Message) from ErrorInfo
        return CadDocument(
            source=Source,
            configurations=Configs,
            parameters=(),
            support_planes=(),
            sketches=(),
            selections=(),
            feature_timeline=tuple(
                FeatureStep(
                    id=f"sldprt:feature:{Feature.object_id}",
                    name=Feature.name,
                    kind=FeatureKind.KNative,
                    order=Order,
                    attributes=FreezeMapping({"native_class": Feature.class_name}),
                )
                for Order, Feature in enumerate(Model.features)
            ),
            bodies=(),
            diagnostics=(Diagnostic(code="sldprt.joined_unresolved", message=Message),),
        )
