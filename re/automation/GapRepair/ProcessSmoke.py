import json
from pathlib import Path

from CatalogueReplay import sha256
from CodecPatch import snapshot
from CodecPromotion.Qualification import run_probe
from GapRepair.Groups import findings
from GapRepair.Offline import compare
from ReaderEvidence import reader_evidence


FIXTURES = Path("re/solidworks/measurements/2026/SavedEditRepair/Fixtures")
MODULE = Path("src/convert/adapters/solidworks/Core/Adapter.py")
PROBE = Path(__file__).with_name("ReadSaved.py").resolve()
DEPTH_OFFSET = """

ReadOriginal = ReadAction


def ReadAction(Instance, Source, Options=None):
    Document = ReadOriginal(Instance, Source, Options)
    return Replace(Document, feature_timeline=tuple(
        Replace(Step, definition=Replace(Step.definition, length=Replace(
            Step.definition.length, value=Step.definition.length.value + 1.0,
        ))) if isinstance(Step.definition, ExtrusionFeature) and Step.definition.length is not None
        else Step for Step in Document.feature_timeline
    ))
"""


def saved_fixture(root, work):
    fixture = root / FIXTURES
    manifest = json.loads((fixture / "Manifest.json").read_bytes())["files"]
    sample = work / "Run01.SLDPRT"
    raw = (fixture / sample.name).read_bytes()
    report_name = sample.with_suffix(".json").name
    captured = (fixture / report_name).read_bytes()
    for name, data in ((sample.name, raw), (report_name, captured)):
        if manifest[name] != {"sha256": sha256(data), "bytes": len(data)}:
            raise ValueError(f"saved-edit fixture changed: {name}")
    sample.write_bytes(raw)
    sample.chmod(0o644)
    native = json.loads(captured)
    extrude, = (item for item in native["semantics"]["features"] if item["kind"] == "extrude")
    feature_tree = [
        {**feature, "operation": {"kind": "extrude", "end1": 0, "depth1_m": extrude["length_mm"] / 1000}}
        if feature["name"] == extrude["name"] else feature
        for feature in native["features"]
    ]
    evidence = {
        "source_sha256": sha256(raw),
        "capture_result_sha256": sha256(captured),
        "report_sha256": sha256(captured),
        "bundle_sha256": sha256(raw),
        "independent": True,
        "verification_mode": "fresh_process",
        "observations": {"feature_tree": feature_tree, "sketches": native["sketches"]},
    }
    return sample, evidence


def exercise_saved_reader(root, work, image, base):
    tree = work / "SavedReader"
    tree.mkdir()
    snapshot(tree, base)
    sample, evidence = saved_fixture(root, work)
    module = tree / MODULE
    original = module.read_bytes()
    module.write_bytes(original + DEPTH_OFFSET.encode("utf-8"))
    baseline = json.loads(run_probe(tree, sample, image, tree, PROBE, [], 64 * 1024 * 1024))
    module.write_bytes(original)
    candidate = json.loads(run_probe(tree, sample, image, tree, PROBE, [], 64 * 1024 * 1024))

    before = {"status": "unresolved", **reader_evidence(baseline, native_evidence=evidence)}
    key, = (
        identity for identity, (rule, _) in findings(before, baseline).items()
        if rule["reason"] == "native_source_comparison_mismatch"
    )
    repaired = compare(key, before, baseline, candidate, evidence)
    unfixed = compare(key, before, baseline, baseline, evidence)
    if (
        repaired["target_after"] != 0
        or repaired["independent_target_match"] is not True
        or repaired["matched_offline"] is not True
        or unfixed["target_after"] != 1
        or unfixed["matched_offline"] is not False
        or sha256(sample.read_bytes()) != evidence["source_sha256"]
    ):
        raise RuntimeError("offline SOLIDWORKS replay did not distinguish the wrong depth from observed depth")
    print("SOLIDWORKS saved reader: offline replay refuted the seeded depth and matched the independent native measurement", flush=True)
