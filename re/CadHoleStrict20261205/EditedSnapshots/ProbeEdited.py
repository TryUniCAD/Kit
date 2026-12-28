import dataclasses
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import traceback

from convert import open_document
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheGraph import ReadCacheGraph
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadHoleCache import ReadHoleCache
from convert.adapters.Fusion.Native.Holes.ReadHoleGraph import ReadHoleGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveSnap
from convert.adapters.Fusion.Native.Projection.ProjectVendor import ProjectVendor
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.Holes.ReadHoleSupport import ReadHoleSupport
from interchange.Records.RecordSource import CadSource

root = Path(__file__).resolve().parents[3]
output = Path(__file__).resolve().parent
rows = []
for name in ("HoleBaseline.f3d", "HoleSimpleEditDiameterMm.f3d", "HoleSimpleEditHoleDepthMm.f3d"):
    path = root / "re/CadCampaign20261204/FusionNative/Inputs" / name
    raw = path.read_bytes()
    model = ReadDocument(raw)
    graph = BuildGraph(model)
    snapshot = ReadMoveSnap(model)
    proof, _, _ = ReadHoleSupport(model, graph)
    serializer = graph.OneClass("BRepSerializer")
    generator = ResolveField(graph, serializer, "topEntityPIDGenerator", "PassiveIdGenerator")
    row = {
        "asset": path.relative_to(root).as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "native_calls": 0,
        "snapshot_root_count": snapshot.Header.RootCount,
        "snapshot_entity_count": len(snapshot.Entities),
        "role_records": [len(ReadCacheSlots(snapshot, index)) for index in range(1, snapshot.Header.RootCount)],
        "passive_scan": list(SeriesItems(generator.Fields["scanOrderIndex"])),
        "current_sketch_passive_id": proof.Context.Sketch.Fields["bodyId"],
        "retained_root_equivalent_to_checked_sketch": snapshot.Header.RootCount == 8 and ReadCacheGraph(snapshot, 6) == ReadCacheGraph(snapshot, 7),
        "predecessor_state": proof.Table.StateId,
        "current_state": proof.History.Stream.CurrentStateId,
        "slack": [{"segment": segment.Metadata.Header.SegmentId, "bytes": len(segment.BulkSlack), "sha256": hashlib.sha256(segment.BulkSlack).hexdigest()} for segment in model.Segments if segment.BulkSlack],
    }
    try:
        document = open_document(path)
        document.AssertValid()
        assert document == open_document(path)
        row["public_status"] = "strict_exposed_baseline"
    except ValueError as error:
        row["public_status"] = "refused"
        row["public_refusal"] = str(error)
    if row["slack"]:
        isolated = dataclasses.replace(model, Segments=tuple(dataclasses.replace(segment, BulkSlack=b"") if segment.Metadata.Header.SegmentId == 1 else segment for segment in model.Segments))
        row["research_isolation"] = {
            "unproven_assumption": "ACT BulkSlack excluded in memory solely to locate the next semantic failure",
            "production_admission": False,
            "emitted_document": False,
            "original_source_and_tail_modified": False,
        }
        try:
            rectangle, stock = ReadMoveSketch(graph, proof.Context)
            strict_proof = ReadHoleGraph(isolated, graph, rectangle, stock)
            roles = ReadHoleCache(isolated, graph, strict_proof, snapshot)
            row["research_isolation"]["complete_passive_owner_and_disjoint_record_proof"] = [len(role) for role in roles]
            document = ProjectVendor(isolated, CadSource("fusion.f3d", str(path), row["sha256"]))
            document.AssertValid()
            row["research_isolation"].update(result="all subsequent semantic checks pass", bodies=len(document.bodies), features=len(document.feature_timeline), volume_mm3=document.bodies[0].topology.volume)
        except ValueError as error:
            row["research_isolation"].update(result="refused", next_error=str(error), traceback=traceback.format_exc())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
    rows.append(row)

pins = {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted((root / "src").rglob("*.py"))}
packed = lzma.compress((json.dumps(pins, sort_keys=True, indent=2) + "\n").encode())
(output / "ReaderPins.json.xz").write_bytes(packed)
report = {
    "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
    "probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "purpose": "Retained derived sketch equality and semantic failure isolation; ACT storage remains unqualified",
    "reader_pins": {"file": "ReaderPins.json.xz", "files": len(pins), "sha256": hashlib.sha256(packed).hexdigest()},
    "results": rows,
    "native_calls": 0,
    "unused_holdouts": 0,
    "completed_features": 0,
    "native_writer": "refused",
    "production_act_guard": "unchanged",
    "remaining": ["diameter origin inertia disagreement retains its existing tolerance refusal", "both edited archives retain two unqualified ACT tail bytes", "unused same-family controls and full feature/native acceptance remain open"],
}
(output / "Report.json").write_text(json.dumps(report, indent=2) + "\n")
for row in rows:
    print(row["asset"], row["public_status"], row.get("research_isolation", {}).get("result", ""), row.get("research_isolation", {}).get("next_error", ""))
