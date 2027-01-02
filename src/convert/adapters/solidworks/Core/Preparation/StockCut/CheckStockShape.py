from convert.adapters.solidworks.Archive.Construction.System.PrincipalFrame import (
    PrincipalFrame,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.HasOneRemnant import (
    HasOneRemnant,
)


# each authored prism spans one axis aligned model box
def ReadStockBox(StockValue: ThroughStock) -> tuple[tuple[float, float], ...]:
    FrameValue = PrincipalFrame(StockValue.AxisValue)
    First, LastValue = StockValue.VerticesValue[0], StockValue.VerticesValue[2]
    Points = tuple(
        tuple(
            UValue * XValue + VValue * YValue + NValue * ZValue
            for UValue, VValue, NValue in zip(
                FrameValue.AxisU, FrameValue.AxisV, FrameValue.NormalValue, strict=True
            )
        )
        for XValue, YValue, ZValue in (
            (*First, 0.0),
            (*LastValue, StockValue.DepthValue),
        )
    )
    return tuple(
        (min(PairValue), max(PairValue)) for PairValue in zip(*Points, strict=True)
    )


# the tool must leave one connected body and the stocks must stay apart before any native bytes are made
def CheckStockShape(PlanValue: TwoStockPlan) -> None:
    FrontBox, RightBox = (ReadStockBox(Value) for Value in PlanValue.StockValues)
    if not any(
        First[1] < Second[0] or Second[1] < First[0]
        for First, Second in zip(FrontBox, RightBox, strict=True)
    ):
        raise ValueError("the two original stocks must have positive separation")
    First, LastValue = (
        PlanValue.StockValues[0].VerticesValue[Index] for Index in (0, 2)
    )
    if not HasOneRemnant(
        First,
        LastValue,
        PlanValue.CircleValue.CenterValue,
        PlanValue.CircleValue.RadiusValue,
    ):
        raise ValueError(
            "circular through cut requires one enclosed hole or one side notch"
        )
