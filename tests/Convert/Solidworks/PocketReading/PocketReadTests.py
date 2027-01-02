from pytest import mark as MarkTests

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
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
        Settings = ReadOptions(include_brep=False, extract_raw_brep=True)
        Design = SldprtAdapter().read(Payload, Settings)
        assert Design.brep is None and not Design.brep_payloads
        assert Design.sketches == Document.sketches
        assert Design.feature_timeline == Document.feature_timeline
        CheckPocketPlan(Design, Model, Depth)
