from dataclasses import replace as ReplaceValue
from io import BytesIO
from pathlib import PureWindowsPath

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import (
    FieldInt,
    RequireRecord,
)
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadFileTable import GetFileRef
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import (
    KDefaultFileId,
    SldprtArchive,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Preparation.Ring.PrepareRing import PrepareRing
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Ring.ReadRingSketch import (
    ReadRingSketch,
)
from convert.adapters.solidworks.Core.TypedResolved.Ring.RingMillimetres import (
    RingMillimetres,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# a keyword name cannot establish that the extrusion owns the same profile or that the profile selects the actual front plane
def CheckRingModel(
    Model: NativeModel, Plane: ArchiveNode, Profile: ArchiveNode, Feature: ArchiveNode
) -> None:
    (Config,) = Model.configurations
    (Sketch,) = Model.sketches
    (Operation,) = Model.operations
    Reference = RequireNative(Profile.FieldsValue["pd_f78"], "moCompRefPlane_c")
    if (
        Config.configuration_id != 0
        or Config.name != "Default"
        or NativeNodeId(Plane)
        != FieldInt(RequireRecord(Reference.FieldsValue["ff0"]), "f00")
        or Sketch.support_plane_id != NativeNodeId(Plane)
        or Sketch.object_id != NativeNodeId(Profile)
        or Sketch.name != ReadNativeName(Profile)
        or Operation.object_id != NativeNodeId(Feature)
        or Operation.name != ReadNativeName(Feature)
        or Operation.profile_id != Sketch.object_id
        or ReadParents(Feature) != (Profile,)
    ):
        raise ValueError(
            "the generated ring has inconsistent plane, sketch or boss owners"
        )


# the actual forward display selects the editable blind depth independently of both radial values
def RingStep(
    Linked: NativeLink, Feature: ArchiveNode, SketchId: str
) -> tuple[FeatureStep, Parameter]:
    EndSpec = RequireNative(Feature.FieldsValue["f818"], "moEndSpec_c")
    Display = RequireNative(EndSpec.FieldsValue["f18"])
    Owner = ReadDepthOwner(Linked, Display)
    Identity = FieldInt(Owner.Dimension.FieldsValue, "f50")
    Depth = RingMillimetres(RequireScalar(Owner.Parameter.FieldsValue["f58"]))
    Length = ParameterValue(Depth, ValueKind.KLength, "mm")
    FeatureId = f"sldprt:feature:{NativeNodeId(Feature)}"
    Driver = Parameter(
        f"sldprt:parameter:{Identity}",
        ReadNativeName(Owner.Parameter),
        Length,
        ParameterRole.KDriving,
        owner_id=FeatureId,
    )
    StepValue = FeatureStep(
        FeatureId,
        ReadNativeName(Feature),
        FeatureKind.KExtrusion,
        0,
        sketch_id=SketchId,
        parameter_ids=(Driver.id,),
        operation=BooleanOp.KCreate,
        definition=ExtrudeFeature(Length),
    )
    return StepValue, Driver


# the independent neutral design contains only decoded authoring inputs and must be sufficient to generate the same records
def RingDesign(
    Model: NativeModel, Linked: NativeLink, Source: CadSource, NameValue: str
) -> CadDocument:
    Roots = Linked.ResolvedValue.RootsValue
    Plane = RequireNative(Roots[13], "moRefPlane_c")
    Profile = RequireNative(Roots[-2], "moProfileFeature_c")
    Feature = RequireNative(Roots[-1], "moExtrusion_c")
    CheckRingModel(Model, Plane, Profile, Feature)
    Datum = SupportPlane(
        f"sldprt:plane:{NativeNodeId(Plane)}", ReadNativeName(Plane), Transform()
    )
    Sketch, Radii = ReadRingSketch(Profile, Datum.id)
    StepValue, Depth = RingStep(Linked, Feature, Sketch.id)
    return CadDocument(
        CadSource("kit-neutral", "<reconstructed design>", Source.sha256),
        (
            Configuration(
                "sldprt:configuration:0", Model.configurations[0].name, active=True
            ),
        ),
        (*Radii, Depth),
        (Datum,),
        (Sketch,),
        (),
        (StepValue,),
        (DesignBody("sldprt:body:1", StepValue.name, StepValue.id),),
        metadata={"name": NameValue},
        units=UnitSystem.KMillimeter,
    )


# comparing every logical stream also checks the fixed centre and label geometry and the enabled merge request in the end record
def ProveRing(
    Archive: SldprtArchive, Model: NativeModel, Linked: NativeLink, Source: CadSource
) -> CadDocument:
    if Archive.file_id != KDefaultFileId:
        raise ValueError("unexpected generated ring file identity")
    Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
    Owner = ArchiveNode.RequireNode(Header.FieldsValue["f38"])
    Locator = GetFileRef(Owner).PathValue
    Epoch = FieldInt(Owner.FieldsValue, "f60")
    Design = RingDesign(Model, Linked, Source, PureWindowsPath(Locator).stem)
    Options = WriteOptions(values={"final_destination": Locator})
    Prepared = PrepareRing(Design, BytesIO(), Epoch, Options, MergeRequest=True)
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Prepared.StreamsValue.items()
    ):
        raise ValueError(
            "ring history differs from the generated stream order or contents"
        )
    return ReplaceValue(Design, source=Source)
