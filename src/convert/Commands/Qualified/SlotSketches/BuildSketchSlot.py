from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcDigest

from convert.Commands.Qualified.SlotSketches.ArcProfile import ArcProfile
from convert.Commands.Qualified.SlotSketches.Drivers.SketchDrivers import SketchDrivers
from convert.Commands.Qualified.SlotSketches.LineProfile import LineProfile
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    KSlotDesign,
    LineSlot,
)
from convert.Commands.Qualified.SlotSketches.SlotMeasures import SlotMeasures
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource
from interchange.serialization.JsonCodec import DumpJson


# equivalent outlines can belong to distinct controls with different edit behavior
def SlotKind(Design: KSlotDesign) -> str:
    if isinstance(Design, LineSlot):
        return (
            "straight-slot"
            if Design.AnchorMode == "start"
            else "centerpoint-straight-slot"
        )
    if isinstance(Design, CenterArcSlot):
        return "centerpoint-arc-slot"
    return "three-point-arc-slot"


# a standalone sketch owns its drivers and reference history without implying an extrusion or body
def BuildSketchSlot(Design: KSlotDesign) -> CadDocument:
    Outline = (
        LineProfile(Design) if isinstance(Design, LineSlot) else ArcProfile(Design)
    )
    AreaValue, Perimeter = SlotMeasures(Outline, Design.Width)
    Drivers = SketchDrivers(Design)
    Digest = CalcDigest(DumpJson(Drivers, IndentSize=None).encode("utf-8")).hexdigest()
    Profile = ReplaceValue(
        Outline,
        parameter_ids=tuple(Entry.id for Entry in Drivers),
        attributes=FreezeMapping(
            {
                "slot.kind": SlotKind(Design),
                "slot.area_mm2": AreaValue,
                "slot.perimeter_mm": Perimeter,
            }
        ),
    )
    Feature = FeatureStep(
        "slot/feature",
        Profile.name,
        FeatureKind.REFERENCE,
        0,
        sketch_id=Profile.id,
    )
    return CadDocument(
        CadSource("kit-neutral", "<authored-in-memory>", Digest),
        (Configuration("slot/configuration", "Default", True),),
        Drivers,
        (SupportPlane("slot/plane", "Front Plane", Transform()),),
        (Profile,),
        (),
        (Feature,),
        (),
        metadata=FreezeMapping({"name": Profile.name}),
        units=UnitSystem.KMillimeter,
    )
