from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordConfig import (
    KeywordConfig,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordFeature import (
    KeywordFeature,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.MakeKeywords import (
    MakeKeywords,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadNodeName,
)
from convert.adapters.solidworks.Core.Preparation.Joined.JoinGraph import JoinGraph
from convert.adapters.solidworks.Core.Preparation.StockCut.StockKeywords import (
    BossRows,
    StockKeyRow,
)


# the measured datum index groups by feature tag and compares decimal identities as text
def AxisKeyOrder(Entry: KeywordFeature) -> tuple[str, str]:
    return Entry.TagValue, str(Entry.IdValue)


# the axis and principal plane entries use feature vocabulary while both actual bosses retain their dimensions
def AxisKeywords(Graph: JoinGraph, Recipe: PartBuildInput, Hinge: ArchiveNode) -> bytes:
    System = Graph.SystemValue
    (Config,) = System.ConfigValues
    ConfigRow = KeywordConfig(
        FieldInt(Config.FieldsValue, "f08"), ReadNodeName(Config), ""
    )
    Bosses = BossRows(System, Graph.BossValues, Recipe)
    Labels = tuple(
        (
            ReplaceValue(Entry, KindValue="Plane")
            if Entry.KindValue == "moRefPlane_c"
            else Entry
        )
        for Entry in Bosses
    )
    AxisRow = ReplaceValue(StockKeyRow(Hinge, "Feature"), KindValue="Axis")
    return MakeKeywords(
        ReadNodeName(System.RootValue),
        Recipe.HeaderValue.ModifiedAt,
        (ConfigRow,),
        tuple(sorted((*Labels, AxisRow), key=AxisKeyOrder)),
    )
