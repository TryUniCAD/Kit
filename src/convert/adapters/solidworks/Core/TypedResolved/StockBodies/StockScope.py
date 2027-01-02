from collections.abc import Mapping
from dataclasses import dataclass as DataClass


# each stock keeps its stored body number beside the archive object that proves it
@DataClass(frozen=True, slots=True)
class StockAtom:
    FeatureId: int
    AtomId: int
    SpanValue: Mapping[str, object]


# separate bodies stay countable only while the cut and its one chosen stock travel together
@DataClass(frozen=True, slots=True)
class StockScope:
    Stocks: tuple[StockAtom, ...]
    PickedId: int
    CutId: int
    PickSpan: Mapping[str, object]
