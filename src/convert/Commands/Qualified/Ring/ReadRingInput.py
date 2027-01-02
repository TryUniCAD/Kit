from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadFileTable import GetFileRef
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.TypedResolved.Ring.RingSection import RingSection
from convert.Commands.Qualified.Ring.ReadRingSource import ReadRingSource
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureBody import DesignBody
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource


# the editable ring needs its original owners and exact lengths without a stale solved body or retained archive
def ReadRingInput(Document: CadDocument) -> tuple[CadDocument, str, int]:
    try:
        Fresh, Archive = ReadRingSource(Document)
        (Config,) = Fresh.configurations
        (Result,) = Fresh.bodies
        (Feature,) = Fresh.feature_timeline
        (Profile,) = Fresh.sketches
        if (
            Config.name != "Default"
            or not Config.active
            or Feature.operation is not BooleanOp.KCreate
            or len(Fresh.parameters) != 3
            or "name" not in Fresh.metadata
        ):
            raise ValueError("ring edits require a generated annular boss")
        _ = RingSection(Profile)
        Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
        Owner = ArchiveNode.RequireNode(Header.FieldsValue["f38"])
        Epoch = FieldInt(Owner.FieldsValue, "f60")
        Locator = RequirePartPath(GetFileRef(Owner).PathValue, Epoch)
    except (
        AttributeError,
        ArithmeticError,
        IndexError,
        KeyError,
        TypeError,
    ) as ErrorInfo:
        raise ValueError("invalid generated ring input") from ErrorInfo
    Plain = CadDocument(
        CadSource("kit-neutral", Fresh.source.path, Fresh.source.sha256),
        (Configuration(Config.id, Config.name, active=True),),
        Fresh.parameters,
        Fresh.support_planes,
        Fresh.sketches,
        (),
        Fresh.feature_timeline,
        (DesignBody(Result.id, Result.name, Result.final_feature_id),),
        metadata=FreezeMapping({"name": Fresh.metadata["name"]}),
        units=Fresh.units,
    )
    return Plain, Locator.PathName, Epoch
