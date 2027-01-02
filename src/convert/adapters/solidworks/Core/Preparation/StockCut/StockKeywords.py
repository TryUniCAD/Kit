from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordConfig import (
    KeywordConfig,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordDim import (
    KeywordDim,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordFeature import (
    KeywordFeature,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.MakeKeywords import (
    MakeKeywords,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeCutKeys import (
    MakeCutKeys,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.MakeSketchKeys import (
    MakeSketchKeys,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadNodeName,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockBossGraph import (
    StockBossGraph,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockGraph import (
    TwoStockGraph,
)


# keyword references must address the same feature vertices and children as the resolved graph
def StockKeyRow(
    NodeValue: ArchiveNode,
    TagValue: str,
    Dimensions: tuple[KeywordDim, ...] = (),
    Children: tuple[int, ...] = (),
) -> KeywordFeature:
    return KeywordFeature(
        FieldInt(NodeValue.FieldsValue, "f08"),
        ReadNodeName(NodeValue),
        NodeValue.ClassValue.NameValue,
        TagValue,
        Dimensions,
        Children,
        None,
        None,
    )


# both stock drivers and their owning profiles must remain visible beside the depthless cut
def StockKeywords(
    GraphValue: TwoStockGraph, SettingsValue: PartBuildInput, NameValue: str
) -> bytes:
    return BossKeywords(
        GraphValue.SystemValue,
        GraphValue.BossValues,
        SettingsValue,
        NameValue,
        MakeCutKeys(GraphValue.CutValue, (), SettingsValue.DocumentUnits.LengthUnit),
    )


# a joined pair and two separate stocks share the same ordered sketch and depth records
def BossKeywords(
    SystemValue: PartSystem,
    BossValues: tuple[StockBossGraph, StockBossGraph],
    SettingsValue: PartBuildInput,
    NameValue: str,
    Following: tuple[KeywordFeature, ...] = (),
) -> bytes:
    RowsValue = BossRows(SystemValue, BossValues, SettingsValue)
    RowsValue += Following
    Configs = tuple(
        KeywordConfig(
            FieldInt(NodeValue.FieldsValue, "f08"), ReadNodeName(NodeValue), ""
        )
        for NodeValue in SystemValue.ConfigValues
    )
    return MakeKeywords(
        NameValue, SettingsValue.HeaderValue.ModifiedAt, Configs, RowsValue
    )


# a datum can change keyword grouping while preserving each sketch and its exact parent extrusion
def BossRows(
    SystemValue: PartSystem,
    BossValues: tuple[StockBossGraph, StockBossGraph],
    SettingsValue: PartBuildInput,
) -> tuple[KeywordFeature, ...]:
    UnitValue = SettingsValue.DocumentUnits.LengthUnit
    RowsValue = tuple(
        StockKeyRow(NodeValue, "Feature") for NodeValue in SystemValue.FeatureValues
    )
    for StockValue in BossValues:
        Profile = StockValue.ProfileValue.ProfileValue
        RowsValue += (
            StockKeyRow(Profile, "Sketch"),
            StockKeyRow(
                StockValue.FeatureValue,
                "Extrusion",
                MakeSketchKeys((StockValue.DriverValue,), UnitValue),
                (FieldInt(Profile.FieldsValue, "f08"),),
            ),
        )
    return RowsValue
