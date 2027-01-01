from io import BytesIO

from pytest import mark as MarkTests, raises as ExpectError

from convert import write_document as WriteDocument
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import KShellCases, ShellCase
from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import ReadBlock
from tests.Convert.Solidworks.PartConversion.ShellSolid.CheckShellMass import (
    CheckShellMass,
)
from tests.Convert.Solidworks.PartConversion.ShellSolid.CheckShellWall import (
    CheckShellWall,
)
from tests.Convert.Solidworks.PartConversion.ShellSolid.MakeShellInput import (
    MakeShellInput,
)


# rebuilding the complete typed model from json still needs independent measurement before publication
@MarkTests.parametrize("Request", KShellCases)
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestShellRead(Request: ShellCase, Quick: bool) -> None:
    Payload, Options = MakeShellInput(Request, Quick)
    Document = CadDocument.from_json(ReadBlock(Payload).to_json())
    CheckShellWall(Document, Request)
    CheckShellMass(Document, Request)
    Rebuilt = PrepareNative(Document, BytesIO(), Request.WrittenAt, Options)
    assert Rebuilt.BytesValue == Payload
    Output = BytesIO(b"untouched")
    with ExpectError(ValueError, match="offline native measurement receipt"):
        _ = WriteDocument(
            Document,
            Output,
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            values=Options.values,
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
