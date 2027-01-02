from convert.adapters.solidworks.Archive.Construction.Dimensions.ReadDriverName import (
    ReadDriverName,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.MakeRingArcs import (
    CheckRings,
)
from convert.adapters.solidworks.Core.Preparation.Ring.CheckRingDoc import CheckRingDoc
from convert.adapters.solidworks.Core.Preparation.Ring.ReadRingArc import ReadRingArc
from convert.adapters.solidworks.Core.Preparation.Ring.ReadRingDepth import (
    ReadRingDepth,
)
from convert.adapters.solidworks.Core.Preparation.Ring.ReadRingLoops import (
    ReadRingLoops,
)
from convert.adapters.solidworks.Core.Preparation.Ring.ReadRingName import ReadRingName
from convert.adapters.solidworks.Core.Preparation.Ring.RingPlan import RingPlan
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumValues import ParameterRole


# the blind graph needs two independently named lengths whose editable owners agree with the exact ordered profile
def PlanRing(DocumentValue: CadDocument) -> RingPlan:
    CheckRingDoc(DocumentValue)
    NameValue = ReadRingName(DocumentValue)
    DepthValue = ReadRingDepth(DocumentValue)
    Profile = DocumentValue.sketches[0]
    Center, Outer, Inner = ReadRingLoops(Profile)
    OuterValue, OuterParam = ReadRingArc(DocumentValue, Center, Outer)
    InnerValue, InnerParam = ReadRingArc(DocumentValue, Center, Inner)
    CheckRings(OuterValue, InnerValue)
    if {OuterParam.id, InnerParam.id} != set(
        Profile.parameter_ids
    ) or InnerValue.RadiusValue <= 1e-8:
        raise ValueError("the ring requires two separate active radial drivers")
    for Driver in (OuterParam, InnerParam):
        Label = ReadDriverName(Driver.name)
        if (
            Driver.owner_id != Profile.id
            or Driver.role != ParameterRole.KDriving
            or Driver.expression is not None
            or Driver.attributes
            or Driver.value.unit != "mm"
            or not Label.isprintable()
            or len(Label) > 255
        ):
            raise ValueError("the ring requires named millimetre radius drivers")
    if OuterParam.name.strip().casefold() == InnerParam.name.strip().casefold():
        raise ValueError("the ring requires distinct native radius names")
    return RingPlan(
        NameValue,
        DocumentValue.configurations[0].name,
        DocumentValue.support_planes[0].name,
        "z",
        Profile.name,
        DocumentValue.feature_timeline[0].name,
        DepthValue,
        OuterValue,
        InnerValue,
        OuterParam.name,
        InnerParam.name,
    )
