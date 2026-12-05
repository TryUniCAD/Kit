from dataclasses import dataclass as MakeDataClass

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# live wall dimensions need their complete ownership chain and a separate display cache
@MakeDataClass(frozen=True, slots=True)
class WallOwner:
    DisplayValue: ArchiveNode
    HandleValue: ArchiveNode
    DimensionValue: ArchiveNode
    ParameterValue: ArchiveNode
    Millimetres: float
    CachedMetres: float
    SlotValue: str
