from interchange.Features.Mirrors.Topology.ReadMirrIds import ReadMirrIds
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Mirrors.BoundMirror import BoundMirror
from interchange.Features.Mirrors.Topology.ReadMirrShape import ReadMirrShape
from interchange.Features.Mirrors.Topology.CheckMirrStats import CheckMirrStats


# both complete disjoint result bodies must satisfy the exact defining reflection rather than merely retain equal volume
def CheckMirrorTopo(Document: CadDocument, Definition: BoundMirror) -> None:
    Model = Document.brep
    if Model is None and Document.metadata.get("kit.omitted_brep") is True:
        return
    if (
        not isinstance(Model, BrepModel)
        or len(Model.bodies) != 2
        or Model.pcurves
        or Model.wires
    ):
        raise ValueError("mirror requires complete separate dual solid topology")
    Original = ReadMirrShape(Model, Definition.OriginalBodyId)
    Reflected = ReadMirrShape(Model, Definition.ReflectedBodyId)
    Inventory = ReadMirrIds(Model)
    for Field, References in Original.Owned.items():
        OtherRefs = Reflected.Owned[Field]
        if (
            References.intersection(OtherRefs)
            or References | OtherRefs != Inventory[Field]
        ):
            raise ValueError("mirror result body ownership shares or omits topology")
    Expected = frozenset((-Point[0], Point[1], Point[2]) for Point in Original.Points)
    ExpectedFaces = frozenset(
        frozenset((-Point[0], Point[1], Point[2]) for Point in FaceValue)
        for FaceValue in Original.Faces
    )
    if Reflected.Points != Expected or Reflected.Faces != ExpectedFaces:
        raise ValueError(
            "mirror result geometry violates its selected plane reflection"
        )
    for Identity, Shape in (
        (Definition.OriginalBodyId, Original),
        (Definition.ReflectedBodyId, Reflected),
    ):
        CheckMirrStats(Document, Identity, Shape)
