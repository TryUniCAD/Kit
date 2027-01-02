from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordTopology import TopologyCounts
from tests.Convert.Solidworks.RingRead.RingBoundary import (
    AssertBoundary,
    AssertMeasures,
)
from tests.Convert.Solidworks.RingRead.RingHistory import AssertHistory
from tests.Convert.Solidworks.RingRead.RingReadTests import RingBytes

# a translated centre makes unintended recentering visible in the rebuilt solid
KCenter = (-7.25, 12.5)

# distinct lengths reveal assignments to the wrong original driver
KOriginal = (4.0, 9.0, 12.75)

# the edited bore fits only when the outer radius changes in the same request
KEdited = (11.5, 15.0, 6.37)


# guarded edits must start with an actual archive read even when the caller skips solid reconstruction
def ReadRing(IncludeBrep: bool = False) -> CadDocument:
    return OpenDocument(
        RingBytes(KCenter, KOriginal),
        source_format=KPartFormatId,
        include_brep=IncludeBrep,
    )


# a detached design must retain source identity and editable owners without stale geometry or archived bytes
def AssertNeutral(
    Source: CadDocument, Model: CadDocument, Sizes: tuple[float, float, float]
) -> None:
    assert Model.source.format_id == "kit-neutral"
    assert (
        Model.source.path == Source.source.path
        and Model.source.sha256 == Source.source.sha256
    )
    assert (
        "solidworks_source_bytes" not in Model.metadata
        and '"$bytes"' not in Model.to_json()
    )
    assert Model.validate() == () and Model.brep is None and not Model.brep_payloads
    assert Model.bodies[0].topology == TopologyCounts()
    assert "solidworks.body_centroid_mm" not in Model.bodies[0].attributes
    assert Model.sketches[0].constraints == Source.sketches[0].constraints
    assert (
        Model.sketches[0].closed_profile_entity_ids
        == Source.sketches[0].closed_profile_entity_ids
    )
    assert Model.bodies[0].id == Source.bodies[0].id
    assert tuple((Driver.id, Driver.owner_id) for Driver in Model.parameters) == tuple(
        (Driver.id, Driver.owner_id) for Driver in Source.parameters
    )
    AssertHistory(Model, KCenter, Sizes)


# only previews can carry a recalculated shell and they must not impersonate recoverable source documents
def AssertPreview(Model: CadDocument, Sizes: tuple[float, float, float]) -> None:
    Restored = CadDocument.from_json(Model.to_json())
    assert Restored == Model and Restored.validate() == ()
    assert Restored.source.format_id == "kit-neutral" and Restored.metadata == {
        "name": "Ring"
    }
    assert Restored.brep is not None and not Restored.brep_payloads
    assert '"$bytes"' not in Restored.to_json()
    AssertHistory(Restored, KCenter, Sizes)
    (Result,) = Restored.bodies
    AssertBoundary(Restored.brep, Result, Sizes)
    AssertMeasures(Result, KCenter, Sizes)
