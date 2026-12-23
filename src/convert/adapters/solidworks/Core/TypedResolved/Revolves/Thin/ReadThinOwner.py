from convert.adapters.solidworks.Archive.Cmgr.CmgrGraph import CmgrGraph
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Checks.CheckPrismAtom import (
    CheckPrismAtom,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Checks.CheckPrismMgr import (
    CheckPrismMgr,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRels import (
    CheckPrismRels,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRoot import (
    CheckPrismRoot,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRoots import (
    CheckPrismRoots,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.PrismNodes import (
    PrismNodes,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Geometry.ReadRevGeom import (
    KRevolveGeomClasses,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Thin.MakeThinOwner import (
    MakeThinOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Thin.ThinRevOwner import (
    ThinRevOwner,
)

# thin cold readback requires every allocated owner of the single measured body profile
KThinGeomClasses = KRevolveGeomClasses - {"moRevolution_c"} | {
    "moRevolutionThin_c",
    "moThinSpec_c",
}


# complete frame and wire ownership must qualify before a portable thin definition can be attached
def ReadThinOwner(LinkValue: NativeLink, ManagerValue: CmgrGraph) -> ThinRevOwner:
    Features = IndexFeatures(LinkValue)
    NodesValue = PrismNodes(LinkValue, ManagerValue, AllowedClasses=KThinGeomClasses)
    CheckPrismRoots(
        Features,
        NodesValue,
        SolidClass="moRevolutionThin_c",
        RequiredClasses=(
            "moThinSpec_c",
            "moRevEndSpec_c",
            "moLineRef_w",
            "moCompSketchEntHandle_c",
        ),
    )
    RootValue = LinkValue.ConfigValue.RootValue
    CheckPrismRoot(RootValue)
    CheckPrismMgr(ManagerValue)
    CheckPrismRels(RootValue)
    (FeatureValue,) = (
        NodeValue
        for NodeValue in Features.values()
        if NodeValue.ClassValue.NameValue == "moRevolutionThin_c"
    )
    CheckPrismAtom(FeatureValue)
    return MakeThinOwner(LinkValue, FeatureValue, Features, NodesValue)
