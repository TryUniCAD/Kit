from __future__ import annotations

import math as MathValue
from interchange.geometry.Models.GeometryCurves import PointGeometry
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension

from interchange.geometry.Models.Sketch import ConstraintRef as RuleRef
from convert.adapters.solidworks.Core.Dimensions.RadialTarget import RadialTarget
from convert.adapters.solidworks.Core.Dimensions.LinePairDrivers import LinePairRefs
from convert.adapters.solidworks.Core.Dimensions.CenterDistances import CenterRefs

if TYPE_CHECKING:
    from convert.adapters.solidworks.Core.Dimensions.RuleContext import RuleContext
    from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule


# local indices repeat across handle classes so a point pair needs independent geometric checks
def HasPairConflict(
    Dimension: NativeDimension,
    RuleValue: NativeRule,
    Context: RuleContext,
    Resolved: Sequence[str | None],
) -> bool:
    if (
        Dimension.kind != "length"
        or Dimension.SegmentIndices is not None
        or len(Dimension.operands) != 2
        or len(Resolved) != 2
        or not all(Resolved)
    ):
        return Dimension.AxisClass is not None
    Points = {
        Entity.id: Entity.geometry.point
        for Entity in Context.MarkerGeometry
        if Entity.id in Resolved and isinstance(Entity.geometry, PointGeometry)
    }
    FirstId, SecondId = Resolved
    if (
        FirstId is None
        or SecondId is None
        or FirstId not in Points
        or SecondId not in Points
    ):
        return Dimension.AxisClass is not None
    First, Second = Dimension.operands
    if (
        First.kind_code != Second.kind_code
        or First.entity_index == Second.entity_index
        or FirstId == SecondId
        or Dimension.value_mm is None
        or not MathValue.isfinite(Dimension.value_mm)
        or RuleValue.references
        != tuple(
            f"native:{DimensionValue.kind_code:04x}:{DimensionValue.entity_index}"
            for DimensionValue in Dimension.operands
        )
    ):
        return True
    DeltaX = abs(Points[FirstId].x - Points[SecondId].x)
    DeltaY = abs(Points[FirstId].y - Points[SecondId].y)
    if Dimension.AxisClass is not None:
        if (
            Dimension.native_value is None
            or not MathValue.isclose(
                Dimension.native_value * 1000,
                Dimension.value_mm,
                rel_tol=1e-10,
                abs_tol=1e-8,
            )
            or not MathValue.isfinite(DeltaX)
            or not MathValue.isfinite(DeltaY)
            or not 0 <= First.entity_index < 0x777F
            or not 0 <= Second.entity_index < 0x777F
        ):
            return True
        Projection = DeltaX if Dimension.AxisClass == "sgPntPntHorDist" else DeltaY
        return Dimension.AxisClass not in {
            "sgPntPntHorDist",
            "sgPntPntVertDist",
        } or not MathValue.isclose(
            Projection, Dimension.value_mm, rel_tol=1e-10, abs_tol=1e-8
        )
    return not any(
        MathValue.isclose(Length, Dimension.value_mm, rel_tol=1e-10, abs_tol=1e-8)
        for Length in (DeltaX, DeltaY, MathValue.hypot(DeltaX, DeltaY))
    )


# the resolved point refs still need an axis kind or a witnessed fallback
def BindRuleKindMut(
    RuleValue: NativeRule,
    References: list[RuleRef],
    ContextMut: RuleContext,
    Dimension: NativeDimension | None,
    Dimensions: Sequence[NativeDimension],
) -> tuple[list[RuleRef], str]:
    KindValue = RuleValue.kind
    if Dimension is not None and Dimension.AxisClass is not None:
        if len(Dimensions) != 1 or len(References) != 2 or RuleValue.kind != "distance":
            return [], KindValue
        return References, (
            "distance_x" if Dimension.AxisClass == "sgPntPntHorDist" else "distance_y"
        )
    Radial = Dimension is not None and Dimension.kind in {"diameter", "radius"}
    if (
        Radial
        and len(RuleValue.references) == 1
        and RuleValue.references[0].startswith("native:")
    ):
        References = []
    if not References and Radial and Dimension is not None and len(Dimensions) == 1:
        CircleId = RadialTarget(Dimension, RuleValue, ContextMut.MarkerCircles)
        if CircleId is not None:
            References = [RuleRef(CircleId)]
            KindValue = Dimension.kind
    if (
        not References
        and not Radial
        and RuleValue.parameter is not None
        and Dimension is not None
        and Dimension.value_mm is not None
    ):
        KeyValue = round(Dimension.value_mm, 9)
        Available = ContextMut.Candidates.get(KeyValue, [])
        if Available:
            Index = ContextMut.DimensionUsage[KeyValue] % len(Available)
            EntityId, KindValue = Available[Index]
            ContextMut.DimensionUsage[KeyValue] += 1
            References = [RuleRef(EntityId)]
    return References, KindValue


# native circle operands and rectangle measurements need distinct reference binding rules
def BindRuleRefsMut(
    RuleValue: NativeRule,
    RefMap: Mapping[str, str],
    ContextMut: RuleContext,
    Dimension: NativeDimension | None,
    Dimensions: Sequence[NativeDimension],
) -> tuple[list[RuleRef], str]:
    if (
        Dimension is not None
        and Dimension.LineOffset is not None
        and len(Dimensions) == 1
    ):
        return (
            CenterRefs(Dimension, RuleValue, ContextMut.MarkerGeometry),
            RuleValue.kind,
        )
    if (
        Dimension is not None
        and Dimension.LinePairOffsets is not None
        and len(Dimensions) == 1
    ):
        PairValue = LinePairRefs(Dimension, RuleValue, ContextMut.MarkerGeometry)
        if Dimension.kind == "angle":
            return PairValue, "angle" if PairValue else RuleValue.kind
        if (
            PairValue
            or Dimension.value_mm is None
            or not ContextMut.Candidates.get(round(Dimension.value_mm, 9))
        ):
            return PairValue, RuleValue.kind
    ResolvedRefs = [RefMap.get(RefValue) for RefValue in RuleValue.references]
    if (
        Dimension is not None
        and Dimension.AxisClass is not None
        and len(ResolvedRefs) == len(Dimension.operands)
    ):
        for Index, Operand in enumerate(Dimension.operands):
            Matches = [
                Entity.id
                for Entity in ContextMut.MarkerGeometry
                if "line_handle_code" in Entity.attributes
                and Entity.attributes.get("point_slot") == Operand.entity_index
                and Entity.attributes["line_handle_code"] != Operand.kind_code
            ]
            if Matches:
                if len(Matches) != 1 or ResolvedRefs[Index] is not None:
                    return [], RuleValue.kind
                ResolvedRefs[Index] = Matches[0]
    if Dimension is not None and HasPairConflict(
        Dimension, RuleValue, ContextMut, ResolvedRefs
    ):
        return [], RuleValue.kind
    References = (
        [RuleRef(Resolved) for Resolved in ResolvedRefs if Resolved is not None]
        if ResolvedRefs and all(ResolvedRefs)
        else []
    )
    return BindRuleKindMut(RuleValue, References, ContextMut, Dimension, Dimensions)
