from __future__ import annotations as Annotations

from dataclasses import replace as Replace
from typing import TYPE_CHECKING

from convert.adapters.solidworks.Core.Dimensions.ReadFinishDim import ReadFinishDim
from convert.adapters.solidworks.Core.Dimensions.ChamferMode import BindFinishAngle
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar

if TYPE_CHECKING:
    from convert.adapters.solidworks.Core.Native import NativeFeature


# measured feature layouts separate finish distances from unrelated saved lengths
KFinishLayouts = {
    ("shell", "moShell_c"): ("thickness", 56),
    ("chamfer", "Chamfer_c"): ("distance", 584),
}


# finish records qualify their dimension copies by owning class and field kind
def RefineFinish(
    Feature: NativeFeature,
    Owned: tuple[NativeScalar, ...],
    Display: LinearDisplay | None,
) -> NativeFeature:
    Layout = KFinishLayouts.get((Feature.kind.casefold(), Feature.class_name))
    if Layout is None or Feature.native_offset is None or Display is None:
        return Feature
    KindValue, MirrorDelta = Layout
    Dimensions = [Item for Item in Feature.dimensions if Item.name == "D1"]
    Scalars = [Item for Item in Owned if Item.name == "D1"]
    if len(Dimensions) != 1 or len(Scalars) != 1 or Dimensions[0].kind != KindValue:
        return Feature
    Refined = ReadFinishDim(
        Dimensions[0],
        Scalars[0],
        Feature.data,
        Feature.native_offset,
        MirrorDelta,
        Display,
        Feature.native_stream,
    )
    return Replace(
        Feature,
        dimensions=tuple(
            (
                Refined
                if Item is Dimensions[0]
                else BindFinishAngle(Item, Owned, Feature.native_stream)
            )
            for Item in Feature.dimensions
        ),
    )


# a known finish layout without corroboration stays native instead of publishing a rounded measurement
def FinishLength(Feature: NativeFeature) -> float | None:
    FeatureKind = Feature.kind.casefold()
    if FeatureKind not in {"chamfer", "shell"}:
        return None
    KindValue = "distance" if FeatureKind == "chamfer" else "thickness"
    Dimensions = [Item for Item in Feature.dimensions if Item.kind == KindValue]
    if len(Dimensions) != 1:
        return None
    Dimension = Dimensions[0]
    if (
        FeatureKind,
        Feature.class_name,
    ) in KFinishLayouts and Dimension.native_stream != Feature.native_stream:
        return None
    return Dimension.value_mm
