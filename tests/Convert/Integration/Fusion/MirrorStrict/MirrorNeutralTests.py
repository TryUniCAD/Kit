from dataclasses import replace as Replace

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Mirrors.ReadMirrGraph import ReadMirrGraph
from convert.adapters.Fusion.Native.Mirrors.SelectMirror import SelectMirror
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import ProjectBody
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.Revolves.JoinRevModels import JoinRevModels
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Integration.Fusion.MirrorStrict.MirrorArchive import (
    KMirrorRoot,
    KMirrorCases,
)


# equal volume valid boundary geometry cannot replace the actual reflected result with a coincident source duplicate
def CheckMirrSolid() -> None:
    Source = KMirrorRoot / KMirrorCases[0][0]
    Document = OpenDocument(Source)
    Graph = BuildGraph(ReadDocument(Source.read_bytes()))
    Context, Feature = SelectMirror(Graph)
    Rectangle, Shape = ReadMoveSketch(Graph, Context)
    Proof = ReadMirrGraph(Graph, Context, Feature, Rectangle)
    Original, _ = ProjectBody(Context, Shape, Document.materials[0].id)
    CopyContext = Replace(Context, BodyNode=Proof.Result, DcBody=Proof.Anchor)
    Coincident, WrongBody = ProjectBody(CopyContext, Shape, Document.materials[0].id)
    WrongBody = Replace(WrongBody, final_feature_id=Feature.Identity)
    Changed = Replace(
        Document,
        bodies=(Document.bodies[0], WrongBody),
        brep=JoinRevModels((Original, Coincident)),
    )
    assert Changed.brep is not None
    assert not Changed.brep.GetErrors(frozenset(Value.id for Value in Changed.bodies))
    assert (
        Changed.bodies[0].topology.volume == Changed.bodies[1].topology.volume == 8000
    )
    with Pytest.raises(ValueError, match="mirror"):
        Changed.AssertValid()
    with Pytest.raises(ValueError, match="mirror"):
        CadDocument.from_json(Changed.to_json()).AssertValid()
