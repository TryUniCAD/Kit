from hashlib import sha256
from json import dumps

from interchange.document.Models.DocumentModel import CadDocument

HISTORY_NAME_KEY = "solidworks.model_header_history_name"


def history_name(document: CadDocument) -> str | None:
    if HISTORY_NAME_KEY not in document.metadata:
        return None
    name = document.metadata[HISTORY_NAME_KEY]
    if type(name) is not str or not name or "\0" in name:
        raise ValueError("ModelHeader history name requires a nonempty native string")
    return name


def bind_source_history(request_bytes: bytes, request_sha256: str, source: bytes) -> bytes:
    """Derive the root history name from the source bound to a P03 request."""
    from .CheckP03CandidateIntent import target_document
    from EncoderRoundTrip.Artifacts import canonical_json
    from HeaderLogs import ReadHeaderLogs
    from SemanticComparison import bounded_json
    from convert.adapters.solidworks.Container.Archive import ContainerMo
    from convert.adapters.solidworks.Container.Container import SldprtArchive

    if sha256(request_bytes).hexdigest() != request_sha256:
        raise ValueError("P03 history request does not match the retained SHA-256")
    document, _ = target_document(request_bytes)
    record = bounded_json(request_bytes)
    evidence = record.get("source_evidence")
    if (
        not isinstance(evidence, dict)
        or evidence.get("source_sha256") != sha256(source).hexdigest()
    ):
        raise ValueError("P03 history source does not match the bound archive SHA-256")
    archive = SldprtArchive.from_bytes(source)
    header = archive.require("Contents/Config-0-ModelHeader")
    if header != archive.require("Header2"):
        raise ValueError("P03 history requires matching ModelHeader copies")
    _, logs = ReadHeaderLogs(header, ContainerMo(archive.streams))
    name = logs.Revisions[0].Name
    existing = history_name(document)
    if existing is not None and existing != name:
        raise ValueError("P03 target history name disagrees with the source owner")
    wire = bounded_json(record["target_document"])
    metadata = wire.get("metadata", {})
    if not isinstance(metadata, dict):
        raise ValueError("P03 target requires a document metadata object")
    wire["metadata"] = {**metadata, HISTORY_NAME_KEY: name}
    target = dumps(wire, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
    if history_name(CadDocument.from_json(target)) != name:
        raise ValueError("P03 target did not retain the source history name")
    return canonical_json(
        {
            **record,
            "target_document": target,
            "target_json_sha256": sha256(target.encode("utf-8")).hexdigest(),
        }
    )
