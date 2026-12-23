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
        description="Run provisional ACT real-process repeat and integrity refusals without native calls",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--native-directory", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external process output")
    output.mkdir()
    tests = []
    verify = Path(__file__).with_name("VerifyProvisional.py")
    manifest = json.loads(Path(__file__).with_name("InputScope.json").read_bytes())

    def run(name, directory, pins, success, reason):
        destination = output / (name + "Output")
        command = [
            sys.executable,
            str(verify),
            "--root",
            str(root),
            "--reader-root",
            str(args.reader_root.resolve()),
            "--native-directory",
            str(directory),
            "--pins",
            str(pins),
            "--output",
            str(destination),
        ]
        process = subprocess.run(command, capture_output=True, text=True, timeout=60)
        passed = (
            process.returncode == 0
            if success
            else process.returncode != 0
            and not destination.exists()
            and reason in process.stderr
        )
        tests.append(
            {
                "name": name,
                "returncode": process.returncode,
                "output_created": destination.exists(),
                "expected": reason,
                "passed": passed,
                "stdout": process.stdout.strip(),
                "stderr_tail": process.stderr.splitlines()[-1:],
            }
        )
        if not passed:
            raise ValueError("provisional process check failed: " + name)

    run(
        "PinnedRepeat",
        args.native_directory.resolve(),
        args.pins,
        True,
        "pinned provisional repeat, no admission",
    )
    altered = json.loads(args.pins.read_bytes())
    altered["reader_sources"] = dict(altered["reader_sources"])
    altered["reader_sources"][next(iter(altered["reader_sources"]))] = "0" * 64
    wrong = output / "WrongSourcePins.json"
    wrong.write_bytes(encoded(altered))
    run(
        "WrongSourcePin",
        args.native_directory.resolve(),
        wrong,
        False,
        "reader source hashes differ",
    )
    copies = output / "PrivateCopiedInputs"
    copies.mkdir()
    for key in ["capture_report", "capture_receipt", "initial_assessment"]:
        item = manifest[key]
        shutil.copyfile(args.native_directory / item["file"], copies / item["file"])
    for item in manifest["files"]:
        if item["location"] == "native-external":
            shutil.copyfile(args.native_directory / item["file"], copies / item["file"])
    assessment = copies / manifest["initial_assessment"]["file"]
    original = assessment.read_bytes()
    assessment.write_bytes(original + b" ")
    run(
        "ChangedAssessment",
        copies,
        args.pins,
        False,
        "native evidence hash differs: initial_assessment",
    )
    assessment.write_bytes(original)
    native_input = next(
        item for item in manifest["files"] if item["location"] == "native-external"
    )
    path = copies / native_input["file"]
    original = path.read_bytes()
    path.write_bytes(original + b"\0")
    run("ChangedExport", copies, args.pins, False, "native archive hash differs")
    path.write_bytes(original)
    report = {
        "schema": 1,
        "kind": "provisional real-archive CLI integration and integrity refusals; not full native admission",
        "tests": tests,
        "total": len(tests),
        "passed": len(tests),
        "source_pins_sha256": sha256(args.pins.read_bytes()).hexdigest(),
        "tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "native_calls": 0,
        "raw_CAD_published": False,
        "copied_inputs": "external private temporary files only",
        "full_native_admission": False,
    }
    payload = encoded(report)
    (output / "ProcessReport.json").write_bytes(payload)
    print(
        json.dumps(
            {
                "process_report_sha256": sha256(payload).hexdigest(),
                "total": len(tests),
                "passed": len(tests),
                "full_native_admission": False,
            }
        )
    )


if __name__ == "__main__":
    main()
