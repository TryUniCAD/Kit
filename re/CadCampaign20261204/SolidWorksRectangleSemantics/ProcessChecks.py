import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def main():
    parser = argparse.ArgumentParser(
        description="Verify complete real standalone rectangle CLI and integrity refusal processes"
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    root = here.parents[2]
    output = args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external process output")
    output.mkdir()
    pins = json.loads(args.pins.read_bytes())
    checks = []

    def run(name, tool, pin_path, evidence, expected_success, reason):
        target = output / (name + "Output")
        command = [
            sys.executable,
            str(tool),
            "--root",
            str(root),
            "--reader-root",
            str(args.reader_root.resolve()),
            "--evidence-root",
            str(evidence),
            "--pins",
            str(pin_path),
            "--output",
            str(target),
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
        passed = (
            result.returncode == 0
            if expected_success
            else result.returncode != 0
            and not target.exists()
            and reason in result.stderr
        )
        checks.append(
            {
                "name": name,
                "returncode": result.returncode,
                "output_created": target.exists(),
                "passed": passed,
                "expected": reason,
                "stdout_tail": result.stdout.splitlines()[-1:],
                "stderr_tail": result.stderr.splitlines()[-1:],
            }
        )
        if not passed:
            raise ValueError("rectangle CLI integration process failed " + name)

    run(
        "PinnedComplete12",
        here / "Verify.py",
        args.pins,
        args.evidence_root,
        True,
        "complete12 accepted with frozen source and native data",
    )
    wrong = dict(pins)
    wrong["reader_sources"] = dict(pins["reader_sources"])
    wrong["reader_sources"][next(iter(wrong["reader_sources"]))] = "0" * 64
    wrong_path = output / "WrongSourcePins.json"
    wrong_path.write_bytes(encoded(wrong))
    run(
        "WrongSourcePin",
        here / "Verify.py",
        wrong_path,
        args.evidence_root,
        False,
        "reader source pins differ",
    )
    copied = output / "TruthIntegrity" / "SolidWorksRectangleSemantics"
    copied.mkdir(parents=True)
    for name in [
        "Verify.py",
        "InspectRectangle.py",
        "RankConstraints.py",
        "ProcessChecks.py",
        "NativeTruth.json",
        "InputScope.json",
    ]:
        shutil.copyfile(here / name, copied / name)
    sibling = copied.parent / "SolidWorksCutSemantics"
    sibling.mkdir()
    shutil.copyfile(
        here.parent / "SolidWorksCutSemantics/Verify.py", sibling / "Verify.py"
    )
    path = copied / "NativeTruth.json"
    path.write_bytes(path.read_bytes() + b" ")
    run(
        "ChangedNativeTruth",
        copied / "Verify.py",
        args.pins,
        args.evidence_root,
        False,
        "native truth differs from input scope",
    )
    copied_evidence = output / "BundleIntegrity"
    copied_evidence.mkdir()
    scope = json.loads((here / "InputScope.json").read_bytes())
    batch = scope["batches"][0]
    shutil.copyfile(
        args.evidence_root / batch["report"], copied_evidence / batch["report"]
    )
    folder = copied_evidence / ("Batch" + str(batch["batch"]) + "Bundles")
    folder.mkdir()
    path = folder / batch["bundles"][0]["sha256"]
    path.write_bytes(
        (args.evidence_root / folder.name / path.name).read_bytes() + b"\0"
    )
    run(
        "ChangedNativeBundle",
        here / "Verify.py",
        args.pins,
        copied_evidence,
        False,
        "native bundle differs",
    )
    report = {
        "schema": 1,
        "kind": "complete12 real archive CLI processes and strict integrity refusal",
        "checks": checks,
        "total": len(checks),
        "passed": len(checks),
        "source_pins_sha256": sha256(args.pins.read_bytes()).hexdigest(),
        "process_tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "native_calls": 0,
        "fully_decoded_features": 0,
        "raw_or_mutated_cad_published": False,
    }
    raw = encoded(report)
    (output / "ProcessReport.json").write_bytes(raw)
    print(
        json.dumps(
            {
                "process_report_sha256": sha256(raw).hexdigest(),
                "total": len(checks),
                "passed": len(checks),
            }
        )
    )


if __name__ == "__main__":
    main()
