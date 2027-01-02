from convert.Commands.Qualified.Slots.MakeSlotPreview import MakeSlotPreview
from convert.Commands.Qualified.Slots.SlotPreview import SlotPreview
from convert.Commands.Qualified.Slots.StraightSlot import StraightSlot as StraightSlot
from interchange.geometry.Models.VectorPlane import PlaneVector


# only a complete authored design supplies both the length interpretation and the fixed starting centre
def PreviewSlot(Design: StraightSlot) -> SlotPreview:
    if type(Design) is not StraightSlot or type(Design.StartCenter) is not PlaneVector:
        raise ValueError(
            "A straight slot design with a planar start center is required"
        )
    return MakeSlotPreview(Design)
