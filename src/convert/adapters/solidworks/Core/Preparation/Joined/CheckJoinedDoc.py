from convert.adapters.solidworks.Core.Preparation.CheckPlainScope import CheckPlainScope
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from interchange.document.Models.DocumentModel import CadDocument


# a standalone join must account for the complete two step history and its single remaining body
def CheckJoinedDoc(DocumentValue: CadDocument) -> None:
    CheckPlainScope(DocumentValue)
    DocumentValue.assert_valid()
    if (
        DocumentValue.units != "mm"
        or not DocumentValue.capabilities <= KPartWriteCaps
        or DocumentValue.assembly is not None
        or DocumentValue.brep is not None
        or DocumentValue.brep_payloads
        or DocumentValue.materials
        or DocumentValue.meshes
        or DocumentValue.selections
    ):
        raise ValueError("joined bosses require plain millimetre part intent")
    if (
        len(DocumentValue.configurations),
        len(DocumentValue.parameters),
        len(DocumentValue.support_planes),
        len(DocumentValue.sketches),
        len(DocumentValue.feature_timeline),
        len(DocumentValue.bodies),
    ) != (1, 2, 1, 2, 2, 1):
        raise ValueError("joined bosses require two sketches and depths on one plane")
    (ConfigValue,) = DocumentValue.configurations
    if (
        ConfigValue.name != "Default"
        or ConfigValue.active is not True
        or ConfigValue.parent_id is not None
        or ConfigValue.overrides
        or ConfigValue.suppressed_feature_ids
        or ConfigValue.attributes
    ):
        raise ValueError("joined bosses require one active Default configuration")
    Plate, Raised = DocumentValue.feature_timeline
    (ResultBody,) = DocumentValue.bodies
    if (
        type(Plate.order) is not int
        or type(Raised.order) is not int
        or not Plate.order < Raised.order
        or Plate.OutputBodyIds
        or Raised.OutputBodyIds
        or ResultBody.final_feature_id != Raised.id
        or ResultBody.name != Raised.name
        or ResultBody.material_id is not None
        or ResultBody.attributes
    ):
        raise ValueError("the ordered join must own the sole implicit result body")
