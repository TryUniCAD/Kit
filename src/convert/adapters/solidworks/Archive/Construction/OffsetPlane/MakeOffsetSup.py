from convert.adapters.solidworks.Archive.Construction.Geometry.FrameXform import (
    FrameXform,
)
from convert.adapters.solidworks.Archive.Construction.Model.RequireRootNode import (
    RequireRootNode,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetGraph import (
    OffsetGraph,
)
from convert.adapters.solidworks.Archive.Construction.PlanarMates.CompRefFields import (
    CompRefFields,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    RequireRecord,
)


# a sketch must select its registered offset plane independently of the principal support beneath it
def MakeOffsetSup(OwnerValue: ArchiveNode, OffsetValue: OffsetGraph) -> ArchiveNode:
    RequireRootNode(OwnerValue, "moPart_c")
    NodeValue = OffsetValue.FeatureValue
    RequireRootNode(NodeValue, "moRefPlane_c")
    RequireRootNode(OffsetValue.DatumValue, "moRefPlane_c")
    DataValue = ArchiveNode.RequireNode(NodeValue.FieldsValue.get("f6f8"))
    RequireRootNode(DataValue, "moFaceRefPlnData_c")
    Wrapper = RequireRecord(DataValue.FieldsValue.get("f90"))
    Source = ArchiveNode.RequireNode(Wrapper.get("f58"))
    RequireRootNode(Source, "moCompRefPlane_c")
    SourceId = FieldInt(RequireRecord(Source.FieldsValue.get("ff0")), "f00")
    PlaneId = FieldInt(NodeValue.FieldsValue, "f08")
    Driver = OffsetValue.DistanceValue
    if (
        NodeValue.FieldsValue.get("owner") is not OwnerValue
        or OffsetValue.DatumValue.FieldsValue.get("owner") is not OwnerValue
        or SourceId != FieldInt(OffsetValue.DatumValue.FieldsValue, "f08")
        or not 0 <= SourceId < PlaneId < 0x7FFFFFFF
        or DataValue.FieldsValue.get("f98") is not Driver.DisplayValue
        or Driver.DisplayValue.FieldsValue.get("owner") is not NodeValue
        or Driver.HandleValue.FieldsValue.get("ff0") is not Driver.DimensionValue
        or Driver.DimensionValue.FieldsValue.get("f28") is not Driver.ParameterValue
        or Driver.ParameterValue.FieldsValue.get("owner") is not NodeValue
        or DataValue.FieldsValue.get("f20") != FrameXform(OffsetValue.FrameValue)
    ):
        raise ValueError("offset sketch requires its actual local datum and driver")
    Component = ArchiveNode.RequireNode(OwnerValue.FieldsValue.get("f990"))
    RequireRootNode(Component, "moUnitComponent_c")
    if Component.FieldsValue.get("owner") is not OwnerValue:
        raise ValueError("offset support requires the current part component")
    FieldsValue = CompRefFields(Component)
    FieldsValue.update(ff0={"f00": PlaneId, "f08": 2592000}, ff8=None, f100=0)
    return ArchiveNode(RuntimeClass("moCompRefPlane_c", 1), FieldsValue)
