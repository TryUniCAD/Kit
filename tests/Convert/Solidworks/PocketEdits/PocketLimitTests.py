from math import inf as Infinity

from pytest import mark as MarkTests, raises as ExpectError

from convert.api.EditPartSizes import EditPartSizes
from tests.Convert.Solidworks.PocketEdits.ReadPocketEdit import ReadPocketEdit


# the nearer wall bounds a radius and twice that clearance bounds a diameter even when both depths remain valid
@MarkTests.parametrize(
    ("Label", "Tangent"), (("SdkPocketA", 13.5), ("SdkPocketWideBeta", 24.0))
)
def TestPocketLimit(Label: str, Tangent: float) -> None:
    Original = ReadPocketEdit(Label, False, False)
    Stock, Radial, Cutter = Original.parameters
    Edited = EditPartSizes(Original, {Stock.id: 12.0, Cutter.id: 6.0})
    Before = Edited.to_json()
    Invalid: tuple[dict[str, float], ...] = (
        {Stock.id: 6.0},
        {Cutter.id: 12.0},
        {Stock.id: 9.0, Cutter.id: 10.0},
        {Radial.id: Tangent},
        {Radial.id: Tangent + 0.5, Cutter.id: 5.0},
        {Radial.id: 0.0},
    )
    for Changes in Invalid:
        with ExpectError(ValueError):
            _ = EditPartSizes(Edited, Changes)
    assert Edited.to_json() == Before


# a free circle has no editable radial dimension and a shared display name cannot identify either depth
def TestPocketFree() -> None:
    Original = ReadPocketEdit("SdkPocketFree", True, True)
    Stock, Cutter = Original.parameters
    Before = Original.to_json()
    Invalid: tuple[dict[str, float], ...] = (
        {},
        {Stock.id: 18.0, "D1": 4.0},
        {Original.sketches[-1].id: 4.0},
        {Cutter.id: True},
        {Stock.id: Infinity},
        {Cutter.id: -1.0},
        {Cutter.id: float(Stock.value.value)},
    )
    for Changes in Invalid:
        with ExpectError(ValueError):
            _ = EditPartSizes(Original, Changes)
    assert Original.to_json() == Before
