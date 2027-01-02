from hashlib import sha256 as HashBytes

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Assembly.PlanarMates.ReadPlane import ReadVector
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KComponentTreeStream,
    KitDocStream,
)
from convert.adapters.solidworks.Core.Adapter import (
    KSourceBytesKey,
    ReadNativePart,
    SldprtAdapter,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.AxisSupports import (
    AxisSupports,
)
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeaturePlaneAxis import PlaneAxis


# the retained part binds the ordered selections and preserves endpoint precision lost in the public millimetre view
def ReadHinge(Document: CadDocument) -> tuple[str, str, str, float, float]:
    try:
        Payload = Document.metadata.get(KSourceBytesKey)
        Label = Document.source.path
        if (
            not IsColdRead(Document)
            or type(Label) is not str
            or not Label.strip()
            or "\x00" in Label
            or type(Payload) is not bytes
            or HashBytes(Payload).hexdigest() != Document.source.sha256
            or Document.assembly is not None
            or Document.diagnostics
            or len(Document.feature_timeline) != 3
            or not isinstance(Document.feature_timeline[-1].definition, PlaneAxis)
        ):
            raise ValueError("the hinge requires a complete generated joined axis read")
        Archive = SldprtArchive.from_bytes(Payload, Label)
        if (
            Archive.get(KComponentTreeStream) is not None
            or Archive.get(KitDocStream) is not None
        ):
            raise ValueError("the hinge requires a standalone native part")
        Settings = ReadOptions(include_brep=Document.brep is not None)
        Fresh = ReadNativePart(SldprtAdapter(), Archive, Payload, Label, Settings)
        if Document != Fresh or ToJson(Document, IndentSize=None) != ToJson(
            Fresh, IndentSize=None
        ):
            raise ValueError("the hinge input differs from its retained native part")
        _ = AxisSupports(Fresh)
        _, Upper, Right = Fresh.support_planes
        Linked = ReadNativeLink(Archive, 0, ReadSource=None)
        Roots = Linked.ResolvedValue.RootsValue
        if Linked.SavedSource or len(Roots) != 22:
            raise ValueError("the hinge requires a generated joined axis")
        Hinge = RequireNative(Roots[-1], "moRefAxis_c")
        AxisData = RequireNative(Hinge.FieldsValue["f700"], "moPlaneInterAxisData_c")
        Start = ReadVector(AxisData.FieldsValue["f18"])
        Finish = ReadVector(AxisData.FieldsValue["f30"])
        return Fresh.feature_timeline[-1].id, Upper.id, Right.id, Start[2], Finish[2]
    except (AttributeError, ArithmeticError, IndexError, KeyError, TypeError) as Error:
        raise ValueError("invalid generated hinge input") from Error
