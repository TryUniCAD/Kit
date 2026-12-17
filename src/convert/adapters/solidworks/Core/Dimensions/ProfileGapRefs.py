from convert.adapters.solidworks.Core.Dimensions.LinePairDrivers import LinePairRefs
from convert.adapters.solidworks.Core.Dimensions.RuleContext import RuleContext
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
from interchange.geometry.Models.Sketch import ConstraintRef


# counted distance handles can refer to lines published only through the closed profile
def ProfileGapRefs(
    RuleValue: NativeRule,
    Context: RuleContext,
    Dimension: NativeDimension | None,
    Occurrences: int,
) -> list[ConstraintRef]:
    if (
        not Context.ProfileLines
        or Occurrences != 1
        or Dimension is None
        or Dimension.kind != "length"
        or Dimension.LinePairOffsets is None
    ):
        return []
    return LinePairRefs(
        Dimension, RuleValue, (*Context.MarkerGeometry, *Context.ProfileLines)
    )
