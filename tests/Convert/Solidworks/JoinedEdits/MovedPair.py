from pytest import approx as NearValue

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Records.RecordTopology import TopologyCounts
from tests.Convert.Solidworks.JoinedSolids.JoinedView import AssertProfile, AssertShell

# moving the plate entirely beyond the previous boss requires committing both outlines together
KOuter = (41.5, -36.0, 91.5, -6.0)

# an offset rise makes the lateral centroid sensitive to the edited sketch placement
KInner = (55.5, -28.0, 75.5, -18.0)


# both driving ids must survive while their absolute metre depths follow the millimetre request
def AssertMoved(Baseline: CadDocument, Edited: CadDocument) -> None:
    assert Edited.validate() == () and Edited.brep is None
    assert Edited.bodies[0].topology == TopologyCounts()
    assert Edited.metadata == Baseline.metadata and Edited.source == Baseline.source
    assert '"$bytes"' not in Edited.to_json()
    assert tuple(Profile.id for Profile in Edited.sketches) == tuple(
        Profile.id for Profile in Baseline.sketches
    )
    AssertProfile(
        Edited.sketches[0], (KOuter[0], KOuter[1], KOuter[2], KOuter[3], 20.0)
    )
    AssertProfile(
        Edited.sketches[1], (KInner[0], KInner[1], KInner[2], KInner[3], 28.0)
    )
    for Prior, Driver, Owner, Depth in zip(
        Baseline.parameters,
        Edited.parameters,
        Edited.feature_timeline,
        (0.020, 0.028),
        strict=True,
    ):
        assert Driver.id == Prior.id and Driver.owner_id == Prior.owner_id == Owner.id
        assert (Driver.value.value, Driver.value.unit) == (Depth, "m")
        assert Owner.parameter_ids == (Driver.id,)
        assert isinstance(Owner.definition, ExtrudeFeature)
        assert Owner.definition.length == Driver.value


# the common datum leaves only eight millimetres above the plate and no buried interface area
def AssertRise(Preview: CadDocument) -> None:
    assert Preview.validate() == () and Preview.brep is not None
    assert not Preview.brep_payloads and '"$bytes"' not in Preview.to_json()
    (Result,) = Preview.bodies
    AssertShell(Preview.brep, Result)
    BaseVolume = 50 * 30 * 20
    RiseVolume = 20 * 10 * 8
    Volume = BaseVolume + RiseVolume
    Center = tuple(
        (First * BaseVolume + Second * RiseVolume) / Volume
        for First, Second in zip((66.5, -21.0, 10.0), (65.5, -23.0, 24.0), strict=True)
    )
    assert Result.attributes["solidworks.body_centroid_mm"] == NearValue(
        Center, rel=1e-12
    )
    assert Result.topology.volume == NearValue(Volume, rel=1e-12)
    AreaValue = 2 * (50 * 30 + 80 * 20 + 30 * 8)
    assert Result.topology.surface_area == NearValue(AreaValue, rel=1e-12)
    Bounds = Result.topology.bounding_box
    assert Bounds is not None
    Lower, Upper = Bounds.minimum, Bounds.maximum
    assert (Lower.x, Lower.y, Lower.z) == NearValue((41.5, -36.0, 0.0))
    assert (Upper.x, Upper.y, Upper.z) == NearValue((91.5, -6.0, 28.0))
