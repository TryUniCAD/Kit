from dataclasses import replace as ReplaceValue
from io import BytesIO

from pytest import approx as Approx, raises as ExpectError

from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from convert.Commands.Qualified.ProjectPartJson import ProjectPartJson
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import KShellCases
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutMass import (
    CheckCutMass,
    CheckLooseMass,
)
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutShape import (
    CheckCutShape,
)
from tests.Convert.Solidworks.PartConversion.CutSolids.MakeCutInput import MakeCutInput
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import (
    ReadEditable,
    ReadPreview,
)
from tests.Convert.Solidworks.PartConversion.ShellSolid.CheckShellMass import (
    CheckShellMass,
)
from tests.Convert.Solidworks.PartConversion.ShellSolid.MakeShellInput import (
    MakeShellInput,
)
from tests.Convert.Solidworks.PartConversion.SweepSolid.AssertSweep import (
    AssertSweep,
    CheckSweepMass,
)
from tests.Convert.Solidworks.PartConversion.SweepSolid.MakeSweepInput import (
    MakeSweepInput,
)
from tests.Convert.Solidworks.StockCut.MakeCutDoc import KMeasuredCuts
from tests.Convert.Solidworks.SweepWriting.MakeSweepDoc import KMeasuredSweeps


# the selected stock appears last in the projection and neither rebuilt body may inherit publication rights
def TestCutPreview() -> None:
    (Request,) = KMeasuredCuts
    Payload, Options = MakeCutInput(Request)
    Document = ReadEditable(Payload, Options)
    Front, Right = Document.parameters
    Edited = EditPartSizes(Document, {Front.id: 17.0, Right.id: 13.0})
    Preview = ReadPreview(Edited)
    Loose, Result = Preview.Bodies
    First, Other = Request.StocksValue
    Changed = Request._replace(
        StocksValue=(First._replace(DepthValue=17.0), Other._replace(DepthValue=13.0))
    )
    Angle = CheckCutMass(Result, Changed)
    CheckLooseMass(Loose, Changed.StocksValue[1])
    CheckCutShape(Preview.Model, (Result, Loose), Changed, Angle)
    Output = BytesIO(b"untouched")
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            Edited,
            Output,
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            values=Options.values,
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0


# an unmeasured quick archive still defines the cavity after both the cap and the inner walls move
def TestShellEdit() -> None:
    Request = KShellCases[-1]
    Payload, Options = MakeShellInput(Request, Quick=True)
    Native = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=False
    )
    Locator = str(Options.values["final_destination"])
    Document = ProjectPartJson(Native, Locator, Request.WrittenAt)
    Depth, Inset = Document.parameters
    Edited = EditPartSizes(Document, {Depth.id: 32.5, Inset.id: 2.125})
    Preview = ReadPreview(Edited)
    CheckShellMass(
        ReplaceValue(Edited, brep=Preview.Model, bodies=Preview.Bodies),
        Request._replace(DepthValue=32.5, WallValue=2.125),
    )
    Closed = EditPartSizes(Edited, {Inset.id: 11.0})
    with ExpectError(ValueError, match="cavity"):
        _ = PreviewPart(Closed)


# the second measured sweep independently constrains both radii while density alone must leave the boundary unchanged
def TestSweepEdit() -> None:
    Document = ReadEditable(*MakeSweepInput(0))
    Section, PathSize, Density = Document.parameters
    Target = KMeasuredSweeps[1]
    Edited = EditPartSizes(
        Document,
        {Section.id: Target.DiameterValue, PathSize.id: Target.RadiusValue},
    )
    Preview = ReadPreview(Edited)
    (Solid,) = Preview.Bodies
    AssertSweep(Preview.Model, Solid, Target.DiameterValue / 2, Target.RadiusValue)
    CheckSweepMass(Solid, 1)
    Heavier = ReadPreview(EditPartSizes(Edited, {Density.id: 2710.0}))
    (Changed,) = Heavier.Bodies
    assert Heavier.Model == Preview.Model and Changed.topology == Solid.topology
    Volume = Solid.topology.volume
    assert Volume is not None
    assert Changed.attributes["solidworks.body_mass_kg"] == Approx(
        2710.0 * Volume * 1e-9, rel=1e-10
    )
