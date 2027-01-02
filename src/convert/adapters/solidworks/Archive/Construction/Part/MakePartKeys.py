from typing import Protocol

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
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadNodeName,
)


# a simple extrusion contributes only its document title and active depth to the shared keyword encoder
class BossKeyInputs(Protocol):

    # the file title must follow the actual modeled document
    @property
    def NameValue(self) -> str:
        raise NotImplementedError

    # the keyword projection converts this driving length from metres to the document unit
    @property
    def DepthValue(self) -> float:
        raise NotImplementedError


# part keyword rows must project the actual generated feature and configuration identities with the driving depth in explicit presentation units
def MakePartKeys(
    SystemValue: PartSystem,
    FeatureValues: tuple[ArchiveNode, ...],
    InputValue: PartBuildInput,
    PlanValue: BossKeyInputs,
    SketchDims: tuple[KeywordDim, ...] = (),
    AdditionalRows: tuple[KeywordFeature, ...] = (),
) -> bytes:
    ConfigValues = tuple(
        KeywordConfig(
            FieldInt(NodeValue.FieldsValue, "f08"), ReadNodeName(NodeValue), ""
        )
        for NodeValue in SystemValue.ConfigValues
    )
    RowsValue: list[KeywordFeature] = []
    ScaleValue = {"mm": 0.001, "m": 1.0, "in": 0.0254}[
        InputValue.DocumentUnits.LengthUnit
    ]
    for IndexValue, NodeValue in enumerate(FeatureValues):
        TagValue = (
            "Sketch"
            if IndexValue == len(FeatureValues) - 2
            else "Extrusion" if IndexValue == len(FeatureValues) - 1 else "Feature"
        )
        Dimensions = (
            (KeywordDim("D1", PlanValue.DepthValue / ScaleValue, None),)
            if TagValue == "Extrusion"
            else SketchDims if TagValue == "Sketch" else ()
        )
        RowsValue.append(
            KeywordFeature(
                FieldInt(NodeValue.FieldsValue, "f08"),
                ReadNodeName(NodeValue),
                NodeValue.ClassValue.NameValue,
                TagValue,
                Dimensions,
                (),
                None,
                None,
            )
        )
    return MakeKeywords(
        PlanValue.NameValue,
        InputValue.HeaderValue.ModifiedAt,
        ConfigValues,
        (*RowsValue, *AdditionalRows),
    )
