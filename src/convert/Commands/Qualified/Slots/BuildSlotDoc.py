from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcDigest

from convert.Commands.Qualified.Slots.SlotDrivers import SlotDrivers
from convert.Commands.Qualified.Slots.SlotPreview import SlotPreview
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource
from interchange.serialization.JsonCodec import DumpJson


# both document modes need identical driving history and mass properties for reversible edits
def BuildSlotDoc(Preview: SlotPreview, IncludeBrep: bool) -> CadDocument:
    Drivers = SlotDrivers(Preview.Design)
    Digest = CalcDigest(DumpJson(Drivers, IndentSize=None).encode("utf-8")).hexdigest()
    Profile = ReplaceValue(
        Preview.Profile, parameter_ids=tuple(Entry.id for Entry in Drivers[:-1])
    )
    Depth = Drivers[-1]
    Feature = FeatureStep(
        Depth.owner_id,
        "Boss-Extrude1",
        FeatureKind.KExtrusion,
        0,
        sketch_id=Profile.id,
        parameter_ids=(Depth.id,),
        operation=BooleanOp.KCreate,
        definition=ExtrudeFeature(Depth.value, ExtrudeEnd.KBlind),
        OutputBodyIds=("slot/body",),
    )
    Centre = Preview.Centroid
    BodyValue = DesignBody(
        "slot/body",
        Feature.name,
        Feature.id,
        topology=Preview.Topology,
        attributes=FreezeMapping(
            {"solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z)}
        ),
    )
    return CadDocument(
        CadSource("kit-neutral", "<authored-in-memory>", Digest),
        (Configuration("slot/configuration", "Default", True),),
        Drivers,
        (SupportPlane("slot/plane", "Front Plane", Transform()),),
        (Profile,),
        (),
        (Feature,),
        (BodyValue,),
        metadata=FreezeMapping({"name": "Straight Slot"}),
        units=UnitSystem.KMillimeter,
        brep=Preview.Model if IncludeBrep else None,
    )
