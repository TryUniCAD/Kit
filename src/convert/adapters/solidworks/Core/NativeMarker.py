from dataclasses import dataclass as Dataclass


# profile recognition depends on marker identities and their original stream positions
@Dataclass(frozen=True, slots=True)
class NativeMarker:
    offset: int
    length: int
    prefix: str
    native_kind: int
    locus: str
    profile_role: int
    state: float | None
    object_index: int | None
    local_id: int | None
    coordinates_mm: tuple[float, float] | None
    endpoint_indices: tuple[int, int] | None
    construction: bool
    semantic: str
    data: bytes = b""
    coordinates_metres: tuple[float, float] | None = None
    ProjectedHandles: tuple[int, int] | None = None
    CountedConstruction: bool = False
    PointSlot: int | None = None
    SpatialSlot: int | None = None
    SpatialMetres: tuple[float, ...] | None = None
    SpatialEnds: tuple[tuple[float, ...], tuple[float, ...]] | None = None
    OriginOwner: int | None = None
    ProxyMetres: tuple[float, float] | None = None
    ProxyOwner: tuple[int, int, int] | None = None
    ProxyAxis: tuple[float, float, float, float, float, float] | None = None
    AxisSource: tuple[int, int, int, int, int] | None = None
    AxisSourceStream: str | None = None
