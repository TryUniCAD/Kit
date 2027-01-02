from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeBlindPart import (
    MakeBlindByPlan,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicMode,
    KQuickMode,
)
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.Pockets.PocketInput import CurrentPocket, KPocketMetres
from convert.Commands.Qualified.Pockets.ProjectPocket import PocketProject
from convert.Commands.Qualified.RebuildPart import ReadRebuiltPart
from interchange.document.Models.DocumentModel import CadDocument


# original plane points are explicit coordinates rather than a guessed inverse of a rounded display value
def PocketPoint(Value: object) -> tuple[float, float]:
    if not isinstance(Value, tuple):
        raise ValueError("Missing original pocket point")
    Across, Upward = CastValue(tuple[object, ...], Value)
    return RequireScalar(Across), RequireScalar(Upward)


# the original cutter and stock must still agree with the baseline before that design can authenticate an edit
def PocketBaseline(Document: CadDocument) -> PocketPlan:
    PlanValue = CurrentPocket(Document)
    Source = Document.metadata.get(KPocketMetres)
    if not isinstance(Source, Mapping):
        raise ValueError("Missing original pocket dimensions")
    Values = CastValue(Mapping[str, object], Source)
    Original = Values["corners"]
    if (
        not isinstance(Original, tuple)
        or len(CastValue(tuple[object, ...], Original)) != 4
    ):
        raise ValueError("Invalid original pocket rectangle")
    Points = tuple(
        PocketPoint(Point) for Point in CastValue(tuple[object, ...], Original)
    )
    Across, Upward = zip(*Points, strict=True)
    Stock = ReplaceValue(
        PlanValue.BossValue,
        VerticesValue=Points,
        DepthValue=RequireScalar(Values["stock_depth"]),
        WidthValue=max(Across) - min(Across),
        HeightValue=max(Upward) - min(Upward),
    )
    Circle = CircleInput(
        PocketPoint(Values["center"]), RequireScalar(Values["radius"]), 19000
    )
    Limit = ReplaceValue(
        PlanValue.EndValue, DepthValue=RequireScalar(Values["cut_depth"])
    )
    return ReplaceValue(PlanValue, BossValue=Stock, CircleValue=Circle, EndValue=Limit)


# only an exact regenerated archive and a separate read can identify the initial editable projection
def OriginalPocket(Baseline: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Design = PartDesign(Baseline, Locator)
    PlanValue = PocketBaseline(Baseline)
    BaseValue = PlanValue.BossValue
    Recipe = MakePartRecipe(BaseValue, Epoch)
    Settings = ReplaceValue(Recipe, OutputValue=RequirePartPath(Locator, Epoch))
    for Classic, Quick in ((True, False), (False, True), (False, False)):
        Previous = KClassicMode.set(Classic)
        PriorQuick = KQuickMode.set(Quick)
        try:
            Candidate = MakeBlindByPlan(
                Design, Settings, BaseValue, PocketValue=PlanValue
            )
        finally:
            KQuickMode.reset(PriorQuick)
            KClassicMode.reset(Previous)
        if CalcSha(Candidate.BytesValue).hexdigest() == Baseline.source.sha256:
            Source = ReadRebuiltPart(Candidate.BytesValue, Baseline.source.path)
            return PocketProject(Source)
    raise ValueError("Cannot regenerate the original pocket from the design")
