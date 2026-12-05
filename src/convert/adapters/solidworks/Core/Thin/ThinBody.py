from dataclasses import dataclass as MakeDataClass

from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Records.RecordProvenance import ProvenanceSpan


# body binding needs the actual configured atom kernel identity and complete source face proof
@MakeDataClass(frozen=True, slots=True)
class ThinBody:
    FeatureId: int
    AtomId: int
    KernelId: int
    GeometryValue: BrepModel
    Spans: tuple[ProvenanceSpan, ...]
