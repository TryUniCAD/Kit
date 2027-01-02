from decimal import Decimal
from re import fullmatch as MatchNumber

# each sheet owns its exact decimal measurements and any external format reference
KPaperRow = tuple[Decimal, Decimal, Decimal, Decimal, str | None]


# sheet dimensions and ratio terms cannot admit zero denominators or nonfinite measurements
def ReadPositive(TextValue: str) -> Decimal:
    if len(TextValue) > 64 or MatchNumber(r"[0-9]+(?:\.[0-9]+)?", TextValue) is None:
        raise ValueError("drawing measurement is not a supported decimal")
    Value = Decimal(TextValue)
    if not Value.is_finite() or Value <= 0:
        raise ValueError("drawing measurement must be positive and finite")
    return Value


# an external sheet format extends the row after the measurement fields without changing their positions
def ReadPaperRows(TextValue: str) -> dict[str, KPaperRow]:
    if not TextValue.endswith("@@"):
        raise ValueError("unterminated drawing sheet format data")
    Result: dict[str, KPaperRow] = {}
    for Record in TextValue[:-2].split("@@"):
        Parts = Record.split("@")
        if len(Parts) not in (7, 10) or not all(Parts) or Parts[0] in Result:
            raise ValueError("drawing sheet format row is incomplete or repeated")
        FormatPath = Parts[7] if len(Parts) == 10 else None
        if FormatPath is not None and not FormatPath.casefold().endswith(".slddrt"):
            raise ValueError("extended paper row requires a sheet format reference")
        Width, Height, Numerator, Denominator = map(ReadPositive, Parts[2:6])
        Result[Parts[0]] = Width, Height, Numerator, Denominator, FormatPath
    return Result
