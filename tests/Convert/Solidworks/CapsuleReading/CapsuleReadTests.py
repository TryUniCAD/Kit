from pytest import mark as MarkTests

from interchange.Enums.EnumUnits import UnitSystem
from tests.Convert.Solidworks.CapsuleReading.AssertCapBody import AssertCapBody
from tests.Convert.Solidworks.CapsuleReading.AssertCapDesign import AssertCapDesign
from tests.Convert.Solidworks.CapsuleWriting.CapsulePrepTests import PrepareProfile
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import (
    KCapsuleInputs,
    MakeCapsuleDoc,
)
from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import ReadBlock


# the same authored and edited dimensions must survive both strict read modes regardless of compression or input units
@MarkTests.parametrize(("Support", "Factor"), (("Front", 1.23), ("Top", 0.87)))
@MarkTests.parametrize("UnitsValue", (UnitSystem.KMeter, UnitSystem.KMillimeter))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestCapsuleRead(
    Support: str, Factor: float, UnitsValue: UnitSystem, Quick: bool
) -> None:
    Initial = KCapsuleInputs[Support][-1]
    for Depth in (Initial, Initial * Factor):
        Source = MakeCapsuleDoc(Support, Depth, UnitsValue)
        Payload, _ = PrepareProfile(Source, Quick)
        Document = ReadBlock(Payload)
        AssertCapDesign(Document, Source, Depth * 1000)
        AssertCapBody(Document, Support, Depth * 1000)
