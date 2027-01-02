from __future__ import annotations

import math as MathValue
from interchange.geometry.Models.GeometryCurves import ArcGeometry as ArcGeom
from interchange.geometry.Models.GeometryCurves import CircleGeometry as CircleGeom
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
    from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
    from interchange.geometry.Models.Sketch import SketchEntity


# radial constraints require a unique circle with the same measurement and native operand
def RadialTarget(
    Dimension: NativeDimension,
    RuleValue: NativeRule,
    MarkerCircles: tuple[SketchEntity, ...],
) -> str | None:
    if (
        Dimension.value_mm is not None
        and Dimension.native_offset is not None
        and Dimension.native_role in {"driving", "display"}
        and len(Dimension.operands) == 1
        and (
            (Dimension.kind == "diameter" and "<MOD-DIAM>" in Dimension.source_text)
            or (
                Dimension.kind == "radius"
                and Dimension.source_text.lstrip().startswith("R")
            )
        )
    ):
        Operand = Dimension.operands[0]
        Factor = 2 if Dimension.kind == "diameter" else 1
        Matches = [
            Entity
            for Entity in MarkerCircles
            if (
                isinstance(Entity.geometry, CircleGeom)
                or isinstance(Entity.geometry, ArcGeom)
                and Dimension.CircleOffset is not None
            )
            and MathValue.isclose(
                Entity.geometry.radius * Factor,
                Dimension.value_mm,
                rel_tol=1e-9,
                abs_tol=1e-9,
            )
        ]
        if Dimension.CircleOffset is not None:
            Bound = [
                Entity
                for Entity in Matches
                if Entity.provenance is not None
                and len(Entity.provenance.spans) == 1
                and Entity.provenance.spans[0].offset == Dimension.CircleOffset
            ]
            if len(Bound) == 1 and RuleValue.references == (
                f"native:{Operand.kind_code:04x}:{Operand.entity_index}",
            ):
                return Bound[0].id
            return None
        if (
            len(Matches) == 1
            and Matches[0].attributes.get("object_index") == Operand.entity_index + 1
            and sum(
                Entity.attributes.get("object_index") == Operand.entity_index + 1
                for Entity in MarkerCircles
                if isinstance(Entity.geometry, CircleGeom)
            )
            == 1
            and RuleValue.references
            == (f"native:{Operand.kind_code:04x}:{Operand.entity_index}",)
        ):
            return Matches[0].id
    return None
