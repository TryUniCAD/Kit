from interchange.Records.RecordTopology import TopologyCounts
from interchange.document.Models.DocumentModel import CadDocument


# returning to a saved edit must retain the original identity without carrying stale geometry or source bytes
def RestoreOffEdit(Original: CadDocument, Edited: CadDocument) -> CadDocument:
    Serialized = Edited.to_json()
    assert (
        "$bytes" not in Serialized and "solidworks_source_bytes" not in Edited.metadata
    )
    Restored = CadDocument.from_json(Serialized)
    assert Restored == Edited and Restored.to_json() == Serialized
    assert Restored.source.sha256 == Original.source.sha256
    assert Restored.source.path == Original.source.path
    assert Restored.source.container_version == Original.source.container_version
    assert Restored.brep is None and not Restored.brep_payloads
    (Solid,) = Restored.bodies
    assert Solid.topology == TopologyCounts()
    assert "solidworks.body_centroid_mm" not in Solid.attributes
    for Start, Current in zip(Original.parameters, Restored.parameters, strict=True):
        assert Start.id == Current.id
        assert Current.value.unit == "mm"
    return Restored
