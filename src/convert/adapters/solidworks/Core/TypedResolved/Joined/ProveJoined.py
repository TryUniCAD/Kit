from dataclasses import replace as ReplaceValue
from io import BytesIO

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import (
    FieldInt,
    RequireRecord,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadFileTable import GetFileRef
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Container.Container import (
    KDefaultFileId,
    SldprtArchive,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.PrepareAxis import (
    PrepareAxis,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.RecoverAxis import (
    RecoverAxis,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.JoinedDesign import (
    JoinedDesign,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.ReadJoinPair import (
    ReadJoinPair,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange import frozen_mapping as FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordSource import CadSource


# a common front sketch datum needs the actual native feature identity in the public design
def JoinPlaneId(Linked: NativeLink) -> int:
    Profile = RequireNative(Linked.ResolvedValue.RootsValue[17], "moProfileFeature_c")
    Support = RequireNative(Profile.FieldsValue["pd_f78"], "moCompRefPlane_c")
    return FieldInt(RequireRecord(Support.FieldsValue["ff0"]), "f00")


# the public timeline and resolved graph must refer to the same sketch and feature owners in order
def CheckJoinModel(
    Model: NativeModel, Plate: ThroughStock, Raised: ThroughStock, PlaneId: int
) -> None:
    (Config,) = Model.configurations
    if Config.configuration_id != 0 or Config.name != Plate.ConfigName:
        raise ValueError("joined history requires one matching configuration")
    for Profile, Feature, Stock in zip(
        Model.sketches, Model.operations, (Plate, Raised), strict=True
    ):
        if (
            Stock.FeatureId != f"sldprt:feature:{Feature.object_id}"
            or Stock.SketchId != f"sldprt:sketch:{Profile.object_id}"
            or Profile.name != Stock.SketchName
            or Feature.name != Stock.FeatureName
            or Feature.profile_id != Profile.object_id
            or Profile.support_plane_id != PlaneId
        ):
            raise ValueError(
                "joined history has inconsistent sketch or feature identities"
            )


# every stream must be reproduced from the two typed profiles before either read mode can expose the join
def ProveJoined(
    Archive: SldprtArchive, Model: NativeModel, Linked: NativeLink, Source: CadSource
) -> tuple[CadDocument, ThroughStock, ThroughStock]:
    if Archive.file_id != KDefaultFileId:
        raise ValueError("unexpected generated part file identity")
    Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
    Owner = ArchiveNode.RequireNode(Header.FieldsValue["f38"])
    Locator = GetFileRef(Owner).PathValue
    Epoch = FieldInt(Owner.FieldsValue, "f60")
    Plate, Raised = ReadJoinPair(Linked, Locator)
    PlaneId = JoinPlaneId(Linked)
    CheckJoinModel(Model, Plate, Raised, PlaneId)
    Plain = ReplaceValue(Source, attributes=FreezeMapping())
    Design = JoinedDesign(Plain, Plate, Raised, f"sldprt:plane:{PlaneId}")
    Options = WriteOptions(values={"final_destination": Locator})
    if len(Linked.ResolvedValue.RootsValue) == 22:
        Design = RecoverAxis(Design, Linked)
        Prepared = PrepareAxis(Design, BytesIO(), Epoch, Options)
    else:
        Prepared = PrepareJoined(Design, BytesIO(), Epoch, Options)
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Prepared.StreamsValue.items()
    ):
        raise ValueError(
            "joined history differs from the generated stream order or contents"
        )
    return ReplaceValue(Design, source=Source), Plate, Raised
