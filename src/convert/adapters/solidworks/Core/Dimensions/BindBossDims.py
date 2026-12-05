from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Native import NativeDimension, NativeFeature
from convert.adapters.solidworks.Resolved.BossDepth import DepthDisplay
from convert.adapters.solidworks.Resolved.BossEntry import BossOperation


# forward depth and start offset must follow their actual display owners instead of dimension enumeration order
def BindBossDims(
    Feature: NativeFeature, BossValue: BossOperation
) -> NativeFeature | None:
    Displays: tuple[DepthDisplay, ...] = (BossValue["depth_display"],)
    if BossValue["second_depth_display"] is not None:
        Displays += (BossValue["second_depth_display"],)
    if BossValue["start_display"] is not None:
        Displays += (BossValue["start_display"],)
    Replacements: dict[int, NativeDimension] = {}
    for Display in Displays:
        Source = Display["dimension"]
        Matches = tuple(
            Dimension
            for Dimension in Feature.dimensions
            if Dimension.kind == "length" and Dimension.name == Source["parameter_name"]
        )
        if len(Matches) != 1:
            return None
        (Dimension,) = Matches
        Replacements[id(Dimension)] = ReplaceValue(
            Dimension,
            value_mm=Source["metres"] * 1000,
            native_value=Source["metres"],
            native_offset=Source["value_offset"],
        )
    return ReplaceValue(
        Feature,
        native_offset=BossValue["offset"],
        native_end=BossValue["end"],
        dimensions=tuple(
            Replacements.get(id(Dimension), Dimension)
            for Dimension in Feature.dimensions
        ),
    )
