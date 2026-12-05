from convert.Formats.Fusion.DocumentCodec.Model.DocumentForm import DocumentForm
from convert.Formats.Fusion.TSplineCodec.Model.CageEdge import CageEdge
from convert.Formats.Fusion.TSplineCodec.Model.CageFace import CageFace
from convert.Formats.Fusion.TSplineCodec.Model.CageLink import CageLink
from convert.Formats.Fusion.TSplineCodec.Model.CageTopology import CageTopology
from convert.Formats.Fusion.TSplineCodec.Model.CageVertex import CageVertex
from convert.Formats.Fusion.TSplineCodec.Model.CompoundGrip import CompoundGrip
from convert.Formats.Fusion.TSplineCodec.Model.ControlGrip import ControlGrip
from convert.Formats.Fusion.TSplineCodec.Model.CreaseData import CreaseData
from convert.Formats.Fusion.TSplineCodec.Model.EndCondition import EndCondition
from convert.Formats.Fusion.TSplineCodec.Model.GripMapping import GripMapping
from convert.Formats.Fusion.TSplineCodec.Model.GripOwner import GripOwner
from convert.Formats.Fusion.TSplineCodec.Model.SurfaceHeader import SurfaceHeader
from convert.Formats.Fusion.TSplineCodec.Model.TsplineSurface import TsplineSurface

# native form records need explicit registration to retain the document and embedded cage state
KFormTypes: tuple[type[object], ...] = (
    DocumentForm,
    CageEdge,
    CageFace,
    CageLink,
    CageTopology,
    CageVertex,
    CompoundGrip,
    ControlGrip,
    CreaseData,
    EndCondition,
    GripMapping,
    GripOwner,
    SurfaceHeader,
    TsplineSurface,
)
