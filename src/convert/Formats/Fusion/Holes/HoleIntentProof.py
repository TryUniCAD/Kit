from dataclasses import dataclass as MakeDataClass

from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable


# checked source identities remain shared across parameter support recipe and placement proofs without substituting current unqualified geometry
@MakeDataClass(frozen=True, slots=True)
class HoleIntentProof:
    Context: ExtrudeContext
    Feature: NativeNode
    Origin: NativeNode
    AxisValue: NativeNode
    Target: NativeNode
    Backend: NativeNode
    PointRef: NativeNode
    AxisRef: NativeNode
    History: JournalModel
    Table: LiveTable
    BodySlot: int
