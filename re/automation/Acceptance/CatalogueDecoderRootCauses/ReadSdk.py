import json
import sys
from hashlib import sha256
from pathlib import Path

# isolate reader imports to the checkout under evaluation
root = Path(sys.argv[1]).resolve(strict=True)

# bind each archive to its expected source digest
manifest = Path(sys.argv[2]).resolve(strict=True)

# prevent stale evidence from mixing with this run
output = Path(sys.argv[3]).resolve()
output.mkdir(exist_ok=False)
sys.path[:0] = [str(root / "src"), str(root / "re/automation")]
from FailureRecovery.PublicDocument import PublicDocument
from FailureRecovery.CompareDocument import CompareDocument
from ReaderEvidence import reader_evidence
from FailureRecovery.Fingerprints import SourceFingerprint

# detect reader changes across the entire batch
pins = SourceFingerprint(root, "public_decode_document")

# withhold the result index until the reader is verified
rows = []
for index, entry in enumerate(json.loads(manifest.read_bytes())["inputs"]):
    raw = Path(entry["path"]).read_bytes()
    if sha256(raw).hexdigest() != entry["source_sha256"]:
        raise ValueError(f"Source SHA-256 mismatch for {entry['path']}")
    report, neutral = PublicDocument(raw, "solidworks")
    if report["status"] != "parsed":
        raise ValueError(f"Reader failed to parse {entry['path']}")
    if report["deterministic"] is not True:
        raise ValueError(f"Non-deterministic reader result for {entry['path']}")
    document = json.loads(neutral)
    checked = reader_evidence(document, native_evidence=entry["native_evidence"])
    compared = CompareDocument(raw, report, neutral, entry["native_evidence"])
    if compared["portable_complete"] is not False or compared["status"] != "unresolved":
        raise ValueError(f"Expected unresolved comparison for {entry['path']}")
    target = output / (str(index) + ".json")
    target.write_text(neutral, encoding="utf-8")
    rows.append(
        {
            "key": entry["key"],
            "source_sha256": entry["source_sha256"],
            "neutral_sha256": report["neutral_sha256"],
            "neutral_file": str(target),
            "unresolved": checked["unresolved"],
            "report": compared,
        }
    )

if SourceFingerprint(root, "public_decode_document") != pins:
    raise RuntimeError("Reader source fingerprint changed during decoding")
(output / "SdkSources.json").write_text(json.dumps(pins, indent=2) + "\n")
(output / "Results.json").write_text(json.dumps(rows, indent=2) + "\n")
print(
    json.dumps(
        {
            "archives": len(rows),
            "unresolved": sum(len(row["unresolved"]) for row in rows),
            "portable_complete": False,
        }
    )
)
