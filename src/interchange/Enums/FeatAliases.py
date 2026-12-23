from __future__ import annotations

from typing import ClassVar, Self

from interchange.Enums.EnumBase import WireEnum


# legacy feature attribute names remain typed without duplicating the canonical wire enum declaration
class FeatAliases:
    KExtrusion: ClassVar[Self]
    KRevolution: ClassVar[Self]
    KSweep: ClassVar[Self]
    KLoft: ClassVar[Self]
    KHole: ClassVar[Self]
    KHelix: ClassVar[Self]
    KFillet: ClassVar[Self]
    KChamfer: ClassVar[Self]
    KShell: ClassVar[Self]
    KDraft: ClassVar[Self]
    KPattern: ClassVar[Self]
    KMirror: ClassVar[Self]
    KScale: ClassVar[Self]
    KMove: ClassVar[Self]
    KOffset: ClassVar[Self]
    KPrimitive: ClassVar[Self]
    KSurface: ClassVar[Self]
    KRefine: ClassVar[Self]
    KReverse: ClassVar[Self]
    KBoolean: ClassVar[Self]
    KImported: ClassVar[Self]
    KReference: ClassVar[Self]
    KNative: ClassVar[Self]


# feature compatibility attributes must refer to the real canonical members without changing the existing pruned member map
def BindFeatMut(KindType: type[WireEnum]) -> None:
    for Value in KindType.__members__.values():
        setattr(KindType, "K" + Value.name.capitalize(), Value)
