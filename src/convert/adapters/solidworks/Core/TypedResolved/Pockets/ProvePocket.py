from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeBlindPart import (
    MakeBoundBlind,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.CheckPocketWall import (
    CheckPocketWall,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.TypedResolved.Pockets.PocketOwner import (
    PocketOwner,
)
from interchange.Enums.EnumUnits import UnitSystem


# neither read mode can qualify an archive with a different end display parent stream or file epoch
def ProvePocket(Owner: PocketOwner, Archive: SldprtArchive) -> None:
    PlanValue = Owner.PlanValue
    Stock = PlanValue.BossValue
    Circle = PlanValue.CircleValue
    CenterX, CenterY = Circle.CenterValue
    CheckPocketWall(
        tuple(
            (Across / 0.001, Upward / 0.001) for Across, Upward in Stock.VerticesValue
        ),
        CircleInput(
            (CenterX / 0.001, CenterY / 0.001), Circle.RadiusValue / 0.001, 19000
        ),
    )
    if not 0.0 < PlanValue.EndValue.DepthValue / 0.001 < Stock.DepthValue / 0.001:
        raise ValueError("pocket leaves no floor in document units")
    Recipe = MakePartRecipe(PlanValue.BossValue, Owner.Epoch)
    Output = RequirePartPath(Owner.Locator, Owner.Epoch)
    Settings = ReplaceValue(Recipe, OutputValue=Output)
    Prepared = MakeBoundBlind(
        UnitSystem.KMillimeter, Settings, PlanValue.BossValue, PocketValue=PlanValue
    )
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Prepared.StreamsValue.items()
    ):
        raise ValueError(
            "generated pocket disagrees with its complete stream order or contents"
        )
