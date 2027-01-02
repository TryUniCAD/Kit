from pytest import mark as MarkTests

from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import ReadBlock
from tests.Convert.Solidworks.PocketReading.CheckPocketBody import CheckPocketBody
from tests.Convert.Solidworks.PocketReading.CheckPocketPlan import CheckPocketPlan
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import (
    KPocketCases,
    MakePocketDoc,
)
from tests.Convert.Solidworks.PocketWriting.PocketPrepTests import BuildPocket


# the same stock and tool relationships must survive both strict read modes before and after each depth edit
@MarkTests.parametrize("Label", tuple(KPocketCases))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestPocketRead(Label: str, Quick: bool) -> None:
    Model = KPocketCases[Label]
    for Depth in (Model.BlindDepth, Model.EditedDepth):
        Payload, _ = BuildPocket(MakePocketDoc(Label, Depth), Quick)
        Document = ReadBlock(Payload)
        CheckPocketPlan(Document, Model, Depth)
        CheckPocketBody(Document, Model, Depth)
