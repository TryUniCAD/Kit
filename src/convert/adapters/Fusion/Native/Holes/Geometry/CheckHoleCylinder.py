from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleRings import CheckHoleCircle
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepFace


# the blind cylindrical wall must join exactly the top opening and bottom disk with inward material orientation
def CheckHoleCyl(
    Model: BrepModel, Shape: HoleShape, FaceValue: BrepFace, Surface: CylinderSurface
) -> None:
    if FaceValue.same_sense or len(FaceValue.loop_ids) != 2:
        raise ValueError("Hole cylindrical wall has another orientation or trim count")
    SameNumbers(
        (Surface.origin.x, Surface.origin.y, Surface.radius),
        (Shape.Position.x, Shape.Position.y, Shape.Radius),
    )
    Validated: set[float] = set()
    for LoopId in FaceValue.loop_ids:
        for Height, Winding in (
            (Shape.Position.z, 1),
            (Shape.Position.z - Shape.HoleDepth, -1),
        ):
            try:
                CheckHoleCircle(Model, Shape, LoopId, Height, Winding)
            except ValueError:
                continue
            if Height in Validated:
                raise ValueError("Hole cylinder repeats one axial cap")
            Validated.add(Height)
            break
        else:
            raise ValueError(
                "Hole cylinder trim does not join the selected blind depth"
            )
    if len(Validated) != 2:
        raise ValueError("Hole cylinder omits an axial cap")
