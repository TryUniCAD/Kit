from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Dimensions.ReadRectLength import (
    ReadRectLength,
)
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Resolved.ProfileSketch import ProfileSketch


# the typed sketch can recover dimensions lost to rounded keyword values
def BindRectDims(
    Dimensions: tuple[NativeDimension, ...], Profile: ProfileSketch, StreamName: str
) -> tuple[NativeDimension, ...]:
    SavedRows = Profile.Geometry["length_dimensions"]
    Sources = Profile.Members.Distances
    if len(SavedRows) != 2 or len(Sources) != 2 or len(Dimensions) != 2:
        return Dimensions
    Names = {SavedRow["name"] for SavedRow in SavedRows}
    if len(Names) != 2 or Names != {Dimension.name for Dimension in Dimensions}:
        return Dimensions
    First, Second = SavedRows
    if (
        First["native_id"] == Second["native_id"]
        or len(set(First["point_native_ids"]) & set(Second["point_native_ids"])) != 1
    ):
        return Dimensions
    Owners = {
        SavedRow["name"]: (SavedRow, Source)
        for SavedRow, Source in zip(SavedRows, Sources, strict=True)
    }
    Replacements: list[NativeDimension] = []
    for Dimension in Dimensions:
        SavedRow, Source = Owners[Dimension.name]
        if (
            Dimension.kind != "length"
            or (SavedRow["class"], Source.TypeCode, Source.ActivePair)
            != ("sgPntPntDist", 1, True)
            or not Source.Body.Offset
            <= Source.ScalarOffset
            <= Source.Body.EndOffset - 8
        ):
            return Dimensions
        if Dimension.native_offset is not None:
            if (
                Dimension.native_offset != Source.ScalarOffset
                or Dimension.native_value != SavedRow["metres"]
                or Dimension.native_stream not in (None, StreamName)
            ):
                return Dimensions
            Replacements.append(Dimension)
            continue
        if Dimension.native_value is not None or Dimension.native_role not in (
            None,
            "unresolved",
        ):
            return Dimensions
        Length = ReadRectLength(Profile, SavedRow)
        if Length is None:
            return Dimensions
        Replacements.append(
            ReplaceValue(
                Dimension,
                value_mm=Length,
                native_value=SavedRow["metres"],
                native_offset=Source.ScalarOffset,
                native_role="native",
                native_stream=StreamName,
            )
        )
    Result = tuple(Replacements)
    return Dimensions if Result == Dimensions else Result
