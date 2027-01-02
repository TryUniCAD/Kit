from convert.adapters.solidworks.Archive.Construction.Dimensions.DimensionGraph import (
    DimensionGraph,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import ReadRows


# the single angular end must refer to the same local driver through every link in its display chain
def MakeRevEnd(FeatureValue: ArchiveNode, AngleValue: DimensionGraph) -> ArchiveNode:
    DisplayValue = AngleValue.DisplayValue
    HandleValue = AngleValue.HandleValue
    Dimension = AngleValue.DimensionValue
    Parameter = AngleValue.ParameterValue
    Targets = ReadRows(DisplayValue.FieldsValue.get("f850"))
    if (
        FeatureValue.ClassValue != RuntimeClass("moRevolution_c", 1)
        or DisplayValue.ClassValue != RuntimeClass("moDisplayAngularDim_c", 1)
        or DisplayValue.FieldsValue.get("n850") != 1
        or len(Targets) != 1
        or Targets[0].get("o") is not HandleValue
        or HandleValue.FieldsValue.get("ff0") is not Dimension
        or Dimension.FieldsValue.get("f28") is not Parameter
        or any(
            Owner.FieldsValue.get("owner") is not FeatureValue
            for Owner in (DisplayValue, HandleValue, Dimension, Parameter)
        )
    ):
        raise ValueError("revolve end requires one angle owned by the active feature")
    return ArchiveNode(
        RuntimeClass("moRevEndSpec_c", 1),
        {
            "f08": 1,
            "f138": 0,
            "f13c": 0,
            "f0c": 0,
            "f10": 0,
            "f118": None,
            "f120": None,
            "f128": None,
            "f130": None,
            "f38": 0.01,
            "f40": 0.01,
            "f140": 0,
            "f144": 0,
            "f18": DisplayValue,
            "f20": None,
            "f28": None,
            "f30": None,
            "owner": FeatureValue,
        },
    )
