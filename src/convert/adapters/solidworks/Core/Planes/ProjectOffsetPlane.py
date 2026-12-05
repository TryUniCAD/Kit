from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Planes.BindOffsetPlane import BindOffsetPlane
from convert.adapters.solidworks.Core.Planes.OffsetSourceError import OffsetRefusal
from convert.adapters.solidworks.Core.Planes.ReadOffsetSource import ReadOffsetGraph
from convert.adapters.solidworks.Core.Planes.RefuseOffsetPlane import RefuseOffset
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from interchange.document.Models.DocumentModel import CadDocument


# source owners control an atomic replacement while unrelated native planes keep their existing representation
def ProjectOffset(
    Document: CadDocument, Model: NativeModel, Archive: SldprtArchive
) -> CadDocument:
    Selected: tuple[str, ...] = ()
    try:
        Sources = ReadOffsetGraph(Archive, Model.active_configuration_id)
        Selected = tuple(
            f"sldprt:feature:{NativeNodeId(Value.FeatureValue)}" for Value in Sources
        )
        if not Selected:
            return Document
        if len(set(Selected)) != len(Selected):
            raise ValueError(
                "offset typed construction inventory has duplicate identities"
            )
        Candidate = Document
        for Source in Sources:
            Candidate = BindOffsetPlane(Candidate, Model, Source)
        Candidate.assert_valid()
        return Candidate
    except OffsetRefusal as ErrorInfo:
        return RefuseOffset(
            Document,
            tuple(f"sldprt:feature:{Identity}" for Identity in ErrorInfo.Identities),
            str(ErrorInfo),
        )
    except (KeyError, IndexError, TypeError, ValueError, OverflowError) as ErrorInfo:
        if Selected:
            return RefuseOffset(Document, Selected, str(ErrorInfo))
        return Document
