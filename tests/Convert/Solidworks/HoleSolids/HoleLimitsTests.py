from dataclasses import replace as ReplaceValue

from pytest import mark as MarkTests, raises as RaisesError

from convert.api.PreviewHole import PreviewHole, SimpleHoleSpec


# the design view must not admit an invalid hole merely because boundary reconstruction was omitted
@MarkTests.parametrize("IncludeBrep", (False, True))
def TestHoleLimits(IncludeBrep: bool) -> None:
    Sizes = SimpleHoleSpec(40.0, 20.0, 10.0, 10.0, 10.0, 6.0, 5.0)
    for Invalid in (
        ReplaceValue(Sizes, Width=0.0),
        ReplaceValue(Sizes, Height=-20.0),
        ReplaceValue(Sizes, Thickness=0.0, BlindDepth=None),
        ReplaceValue(Sizes, Diameter=0.0),
        ReplaceValue(Sizes, Diameter=-2.0),
        ReplaceValue(Sizes, BlindDepth=0.0),
        ReplaceValue(Sizes, BlindDepth=-1.0),
        ReplaceValue(Sizes, BlindDepth=10.0),
        ReplaceValue(Sizes, BlindDepth=10.125),
        ReplaceValue(Sizes, CenterX=3.0),
        ReplaceValue(Sizes, CenterX=37.0),
        ReplaceValue(Sizes, CenterY=3.0, BlindDepth=None),
        ReplaceValue(Sizes, CenterY=17.0, BlindDepth=None),
        ReplaceValue(Sizes, CenterX=37.5),
        ReplaceValue(Sizes, CenterY=-10.0),
        ReplaceValue(Sizes, Width=float("inf")),
        ReplaceValue(Sizes, CenterX=float("nan")),
        ReplaceValue(Sizes, Diameter=float("inf")),
        ReplaceValue(Sizes, BlindDepth=float("nan")),
        ReplaceValue(Sizes, Thickness=True, BlindDepth=None),
        ReplaceValue(Sizes, Diameter=True),
        ReplaceValue(Sizes, BlindDepth=True),
    ):
        with RaisesError(ValueError):
            _ = PreviewHole(Invalid, IncludeBrep=IncludeBrep)
