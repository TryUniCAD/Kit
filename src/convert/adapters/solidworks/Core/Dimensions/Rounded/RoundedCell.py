from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import isclose as IsClose, isfinite as IsFinite
from re import fullmatch as FullMatch
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import (
    KLinearKinds,
    NativeDimension,
)

# a parameter value cell frames its double twice around a fixed width and flag tail
KCellLead = b"\xff\xff\xff\xff"

# the value cell tail identifies the second numeric copy and its flags
KCellTail = b"\x08\x00\x00\x00\x10\x00\x00\x00\x01\x00\x00\x00\x01\x00\x00\x00"


# value cells inside one feature record preserve offset and exact double pairs
def CellValues(
    RawData: bytes, Start: int, EndOffset: int
) -> tuple[tuple[int, float], ...]:
    Found: list[tuple[int, float]] = []
    TailEnd = max(min(EndOffset, len(RawData)) - 8, 0)
    Index = RawData.find(KCellTail, Start + 12, TailEnd)
    while Index >= 0:
        Offset = Index - 8
        Value, CopiedValue = (
            UnpackFrom("<d", RawData, Offset)[0],
            UnpackFrom("<d", RawData, Index + 16)[0],
        )
        if RawData[Offset - 4 : Offset] == KCellLead and IsClose(
            Value, CopiedValue, rel_tol=1e-12, abs_tol=0.0
        ):
            Found.append((Offset, Value))
        Index = RawData.find(KCellTail, Index + 1, TailEnd)
    return tuple(Found)


# a rounded length label without its own named scalar is the one distinct record cell that rounds to it
def RoundedCell(
    Dimension: NativeDimension,
    Cells: tuple[tuple[int, float], ...],
    Display: LinearDisplay | None,
) -> NativeDimension | None:
    Label = FullMatch(
        r"(R|<MOD-DIAM>)?([0-9]{1,12}(?:[.][0-9]{1,12})?)",
        Dimension.source_text.strip(),
    )
    if (
        Dimension.kind not in KLinearKinds
        or Dimension.native_value is not None
        or Label is None
        or Label.group(1)
        not in {"radius": ("R", None), "diameter": ("<MOD-DIAM>",)}.get(
            Dimension.kind, (None,)
        )
        or Display is None
        or Display.UnitName != "mm"
        or Display.Decimals is None
        or not 0 <= Display.Decimals <= 12
    ):
        return None
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Target = Decimal(Label.group(2))
        PrecisionStep = Decimal(1).scaleb(-Display.Decimals)
        Matches = [
            (Offset, Value)
            for Offset, Value in Cells
            if IsFinite(Value)
            and 0 < Value < 1e6
            and (Decimal(repr(Value)) * 1000).quantize(PrecisionStep) == Target
        ]
    if len({Value for _, Value in Matches}) != 1:
        return None
    Offset, Value = Matches[0]
    return Replace(
        Dimension,
        value_mm=float(Decimal(repr(Value)) * 1000),
        native_value=Value,
        native_offset=Offset,
        native_role="native",
    )
