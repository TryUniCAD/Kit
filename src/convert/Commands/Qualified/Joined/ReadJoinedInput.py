from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadFileTable import GetFileRef
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.Commands.Qualified.Joined.ReadJoinSource import ReadJoinSource
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureBody import DesignBody
from interchange.Records.RecordConfig import Configuration


# the editable design keeps native driver precision and source identity without solved geometry or archive bytes
def ReadJoinedInput(Document: CadDocument) -> tuple[CadDocument, str, int]:
    Fresh, Archive = ReadJoinSource(Document)
    (Config,) = Fresh.configurations
    (Result,) = Fresh.bodies
    if len(Fresh.feature_timeline) not in (2, 3):
        raise ValueError("joined edits require two producers and at most one axis")
    Plate, Raised = Fresh.feature_timeline[:2]
    if (
        Config.name != "Default"
        or not Config.active
        or Plate.operation is not BooleanOp.KCreate
        or Raised.operation is not BooleanOp.KJoin
        or "name" not in Fresh.metadata
    ):
        raise ValueError("joined edits require a generated plate and raised boss")
    Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
    Owner = ArchiveNode.RequireNode(Header.FieldsValue["f38"])
    Epoch = FieldInt(Owner.FieldsValue, "f60")
    Locator = RequirePartPath(GetFileRef(Owner).PathValue, Epoch)
    Plain = CadDocument(
        ReplaceValue(Fresh.source, attributes=FreezeMapping()),
        (Configuration(Config.id, Config.name, active=True),),
        Fresh.parameters,
        Fresh.support_planes,
        Fresh.sketches,
        Fresh.selections,
        Fresh.feature_timeline,
        (DesignBody(Result.id, Result.name, Result.final_feature_id),),
        metadata=FreezeMapping({"name": Fresh.metadata["name"]}),
    )
    return Plain, Locator.PathName, Epoch
