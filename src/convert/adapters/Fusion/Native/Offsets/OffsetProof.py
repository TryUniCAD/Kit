from dataclasses import dataclass as MakeDataClass

from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.Records.RecordParameter import Parameter


# checked face operands retain their predecessor journal and selected topology through independent geometry verification
@MakeDataClass(frozen=True, slots=True)
class OffsetProof:
    Context: ExtrudeContext
    FeatureNode: NativeNode
    Target: NativeNode
    Backend: NativeNode
    History: JournalModel
    Table: LiveTable
    BodySlot: int
    FaceValue: FaceBoundary
    Parameters: tuple[Parameter, ...]
    Feature: FeatureStep
    Selection: Selection
    Distance: float
