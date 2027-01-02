from convert.adapters.solidworks.Archive.Construction.Dimensions.MakePoint import (
    MakePoint,
)
from convert.adapters.solidworks.Archive.Construction.System.MakeDefaultData import (
    MakeDefaultData,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Construction.System.PrincipalFrame import (
    PrincipalFrame,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import RequireNode


# the selected plane keeps its geometric origin while the display corner follows the signed principal tangents
def PlanHingeView(
    SystemValue: PartSystem,
    AxisValue: str,
    Center: tuple[float, float, float],
    Borders: tuple[float, float, float, float],
) -> tuple[ArchiveNode, ArchiveNode, dict[str, object], dict[str, float]]:
    Plane = RequireNode(
        SystemValue.SystemValues.PlaneValues.get(AxisValue), "moRefPlane_c"
    )
    Basis = PrincipalFrame(AxisValue)
    Datum = RequireNode(Plane.FieldsValue.get("f6f8"), "moDefaultRefPlnData_c")
    if (
        SystemValue.FeatureValues.count(Plane) != 1
        or Plane.FieldsValue.get("owner") is not SystemValue.RootValue
        or Plane.FieldsValue.get("f6c0") != MakePoint()
        or Datum.FieldsValue != MakeDefaultData(AxisValue, Basis).FieldsValue
    ):
        raise ValueError("finite hinge requires the original unsized principal planes")
    Corner = {
        Label: RequireScalar(Origin + (Borders[1] * First + Borders[2] * Second))
        for Label, Origin, First, Second in zip(
            "xyz", Center, Basis.AxisU, Basis.AxisV, strict=True
        )
    }
    Display: dict[str, object] = {
        f"b{Index}": Value for Index, Value in enumerate(Borders)
    }
    Display["display_root"] = dict(zip("xyz", Center, strict=True))
    return Plane, Datum, Display, Corner
