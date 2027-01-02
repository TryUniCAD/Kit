from dataclasses import replace as Replace
from struct import error as StructError

from convert.adapters.solidworks.Config.RootLayout import KConfigGen
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.ArchiveCheck import RequireArch
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Parasolid import (
    DecodePartition,
    ParasolidPayload,
)
from convert.adapters.solidworks.Core.Native import KeywordOnlyObjectIds, NativeModel
from convert.adapters.solidworks.Core.Partition.Current.ReadActiveModel import (
    ReadActiveModel,
)
from convert.adapters.solidworks.Core.RectangleOnly.EmptyPartition import (
    IsRectPartEmpty,
)
from convert.adapters.solidworks.Core.RectangleOnly.LinkRectOrigin import LinkRectOrigin
from convert.adapters.solidworks.Core.Scope.ScopeDocument import KScopeUnresolved
from convert.adapters.solidworks.Resolved.Configuration.ReadRectMap import ReadRectMap
from convert.adapters.solidworks.Resolved.RectanglePart import ReadRectPart
from convert.adapters.solidworks.Resolved.ResolvedHead import OpenResolved
from convert.adapters.solidworks.Resolved.SystemPrefix import ReadSysPrefix
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumDocument import Severity
from interchange.Records.RecordDiagnostic import Diagnostic


# a decoded active body contradicts standalone sketch history even if other partition data is incomplete
def CheckRectBodies(Payloads: tuple[ParasolidPayload, ...]) -> None:
    for Payload in Payloads:
        if Payload.kind == "partition":
            Geometry = ReadActiveModel(Payload.data)
            RequireArch(
                Geometry is None or not Geometry.bodies,
                True,
                "standalone rectangle conflicts with decoded body geometry",
            )


# closed history proves sketch ownership while the active partition can corroborate an empty roster
def ProjectRectBody(
    Document: CadDocument, Model: NativeModel, Archive: SldprtArchive
) -> CadDocument:
    ConfigId = Model.active_configuration_id
    if (
        ConfigId is None
        or Model.operations
        or Model.cut_source is not None
        or KScopeUnresolved in Model.diagnostics
        or len(Model.sketches) != 1
        or len(Document.sketches) != 1
        or ContainerMo(Archive.streams) != KConfigGen
    ):
        return Document
    NativeSketch, Sketch = Model.sketches[0], Document.sketches[0]
    ConfigName = f"Contents/Config-{ConfigId}"
    Stream = f"{ConfigName}-ResolvedFeatures"
    if (
        NativeSketch.rectangle is None
        or not NativeSketch.rectangle.IsSketchOnly
        or NativeSketch.native_stream != Stream
        or (Document.brep is not None and Document.brep.bodies)
    ):
        return Document
    try:
        Config, Resolved, Header = (
            Archive.require(ConfigName),
            Archive.require(Stream),
            Archive.get(f"{ConfigName}-ModelHeader"),
        )
        Saved = ReadRectPart(Config, Resolved, KConfigGen, HeaderData=Header)
        Mapping, HasAtom, EmptyRegions = ReadRectMap(Config, KConfigGen, Header)
        Prefix = ReadSysPrefix(OpenResolved(Resolved, Mapping, 18))
        Allowed = (
            {Value.FeatureId for Value in (*Prefix.FirstFolders, *Prefix.LaterFolders)}
            | {Value.FeatureId for Value in Prefix.Planes}
            | {
                Prefix.Details.Cabinet.FeatureId,
                Prefix.Details.Notes.FeatureId,
                Prefix.Details.EndTag.FeatureId,
                Saved.Origin.FeatureId,
                Saved.Profile.FeatureId,
            }
            | KeywordOnlyObjectIds
        )
        RequireArch(
            Saved.IsSketchOnly
            and not HasAtom
            and EmptyRegions
            and Saved == NativeSketch.rectangle,
            True,
            "complete selected standalone rectangle ownership",
        )
        RequireArch(
            {Value.object_id for Value in Model.features} == Allowed
            and len(Model.features) == len(Allowed)
            and {
                Value.attributes.get("native_object_id")
                for Value in Document.feature_timeline
            }
            == Allowed
            and len(Document.feature_timeline) == len(Allowed),
            True,
            "complete standalone source and public feature roster",
        )
        RequireArch(
            (
                NativeSketch.object_id,
                NativeSketch.name,
                Sketch.attributes.get("native_object_id"),
                Sketch.name,
                Sketch.suppressed,
            ),
            (
                Saved.Profile.FeatureId,
                Saved.Profile.NameValue,
                Saved.Profile.FeatureId,
                Saved.Profile.NameValue,
                False,
            ),
            "same active standalone rectangle sketch",
        )
        (Feature,) = (
            Value
            for Value in Document.feature_timeline
            if Value.attributes.get("native_object_id") == Saved.Profile.FeatureId
        )
        RequireArch(
            Feature.sketch_id == Sketch.id
            and Feature.operation is None
            and not Feature.suppressed
            and Sketch.support_plane_id == f"sldprt:plane:{Saved.Datum.FeatureId}"
            and all(
                Value.order < Feature.order
                for Value in Document.feature_timeline
                if Value.attributes.get("native_object_id")
                in (Saved.Datum.FeatureId, Saved.Origin.FeatureId)
            ),
            True,
            "standalone datum origin and sketch dependencies",
        )
        Partition = Archive.get(f"{ConfigName}-Partition")
        Payloads = (
            DecodePartition(Partition, f"{ConfigName}-Partition")
            if Partition is not None
            else ()
        )
        CheckRectBodies(Payloads)
    except (KeyError, IndexError, ValueError, StructError):
        return Document
    Document = LinkRectOrigin(Document, Model, Feature)
    if Partition is not None and IsRectPartEmpty(Partition, Payloads):
        return Replace(Document, bodies=())
    return Replace(
        Document,
        bodies=(),
        diagnostics=(
            *Document.diagnostics,
            Diagnostic(
                code="sldprt.rectangle_partition_unqualified",
                message="The standalone body roster follows complete sketch history; retained partition state remains unqualified.",
                severity=Severity.INFO,
            ),
        ),
    )
