from dataclasses import replace as ReplaceValue

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from interchange import frozen_mapping as FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordDiagnostic import Diagnostic
from interchange.Records.RecordSource import CadSource


# only a fresh profile with two circles can enter this branch before the independent saved source readers
def FindRing(Archive: SldprtArchive, Model: NativeModel) -> NativeLink | None:
    if (
        Model.active_configuration_id != 0
        or len(Model.sketches) != 1
        or any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
    ):
        return None
    try:
        Linked = ReadNativeLink(Archive, 0, ReadSource=None)
        Roots = Linked.ResolvedValue.RootsValue
        if Linked.SavedSource or len(Roots) != 19:
            return None
        Profile = RequireNative(Roots[-2], "moProfileFeature_c")
        _ = RequireNative(Roots[-1], "moExtrusion_c")
        Sketch = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch")
        Fields = Sketch.FieldsValue
        if (
            Fields.get("npoints") != 3
            or Fields.get("narcs") != 2
            or Fields.get("nlines") != 0
            or NativeRecord(Profile.FieldsValue["d5c0"]).get("n2a8") != 0
        ):
            return None
        return Linked
    except (IndexError, KeyError, TypeError, ValueError, ArithmeticError):
        return None


# failure to reproduce a generated ring cannot leave an apparently editable or solved fallback body
def ReadRingPart(
    Archive: SldprtArchive,
    Model: NativeModel,
    Source: CadSource,
    Configs: tuple[Configuration, ...],
    Settings: ReadOptions,
) -> CadDocument | None:
    Linked = FindRing(Archive, Model)
    if Linked is None:
        return None
    from convert.adapters.solidworks.Core.TypedResolved.Ring.ProveRing import (
        ProveRing,
    )

    from convert.adapters.solidworks.Core.TypedResolved.Ring.RingSolid import RingSolid

    try:
        Design = ProveRing(Archive, Model, Linked, Source)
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
        Output = RingSolid(Bound) if Settings.include_brep else Bound
        Output.assert_valid()
        return Output
    except (IndexError, KeyError, TypeError, ArithmeticError, ValueError) as ErrorInfo:
        Message = f"Generated ring boss has no proven design or solid ({ErrorInfo})"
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
            diagnostics=(Diagnostic(code="sldprt.ring_unresolved", message=Message),),
        )
