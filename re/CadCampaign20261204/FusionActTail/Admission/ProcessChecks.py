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
        description="Replay independent area/pose admission at the real process boundary and refuse changed evidence/source/export copies",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument("--capture-directory", type=Path, required=True)
    parser.add_argument("--area-directory", type=Path, required=True)
    parser.add_argument("--root-revalidation", type=Path, required=True)
    parser.add_argument("--remote-preservation", type=Path, required=True)
    parser.add_argument("--root-driver", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    root = args.root.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external process output")
    output.mkdir()
    tests = []
    scope = json.loads(Path(__file__).with_name("InputScope.json").read_bytes())
    verify = Path(__file__).with_name("VerifyAdmission.py")

    def run(name, capture_dir, area_dir, remote_path, pin_path, success, reason):
        destination = output / (name + "Output")
        command = [
            sys.executable,
            str(verify),
            "--root",
            str(root),
            "--capture-directory",
            str(capture_dir),
            "--area-directory",
            str(area_dir),
            "--root-revalidation",
            str(args.root_revalidation.resolve()),
            "--remote-preservation",
            str(remote_path),
            "--root-driver",
            str(args.root_driver.resolve()),
            "--pins",
            str(pin_path),
            "--output",
            str(destination),
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=60)
        passed = (
            result.returncode == 0
            if success
            else result.returncode != 0
            and not destination.exists()
            and reason in result.stderr
        )
        tests.append(
            {
                "name": name,
                "returncode": result.returncode,
                "output_created": destination.exists(),
                "expected": reason,
                "passed": passed,
                "stdout": result.stdout.strip(),
                "stderr_tail": result.stderr.splitlines()[-1:],
            }
        )
        if not passed:
            raise ValueError("admission process check failed: " + name)

    run(
        "PinnedRepeat",
        args.capture_directory,
        args.area_directory,
        args.remote_preservation,
        args.pins,
        True,
        "independent admission repeats; tail refusals retained",
    )
    wrong = json.loads(args.pins.read_bytes())
    wrong["canonical_verifier_sources"] = dict(wrong["canonical_verifier_sources"])
    wrong["canonical_verifier_sources"][
        next(iter(wrong["canonical_verifier_sources"]))
    ] = ("0" * 64)
    pins = output / "WrongSourcePins.json"
    pins.write_bytes(encoded(wrong))
    run(
        "WrongSourcePin",
        args.capture_directory,
        args.area_directory,
        args.remote_preservation,
        pins,
        False,
        "accepted admission source/data pins differ",
    )
    copies = output / "PrivateCopiedCapture"
    copies.mkdir()
    area_copy = output / "PrivateCopiedArea"
    area_copy.mkdir()
    for key in ["capture_report", "capture_receipt", "initial_assessment"]:
        name = scope["evidence"][key]["file"]
        shutil.copyfile(args.capture_directory / name, copies / name)
    for entry in scope["exports"]:
        shutil.copyfile(args.capture_directory / entry["file"], copies / entry["file"])
    area_name = scope["evidence"]["area_report"]["file"]
    shutil.copyfile(args.area_directory / area_name, area_copy / area_name)
    path = area_copy / area_name
    original = path.read_bytes()
    path.write_bytes(original + b" ")
    run(
        "ChangedRawAreaReport",
        copies,
        area_copy,
        args.remote_preservation,
        args.pins,
        False,
        "evidence hash differs: area_report",
    )
    path.write_bytes(original)
    path = copies / scope["evidence"]["initial_assessment"]["file"]
    original = path.read_bytes()
    path.write_bytes(original + b" ")
    run(
        "ChangedHistoricalFailure",
        copies,
        area_copy,
        args.remote_preservation,
        args.pins,
        False,
        "evidence hash differs: initial_assessment",
    )
    path.write_bytes(original)
    path = copies / scope["exports"][0]["file"]
    original = path.read_bytes()
    path.write_bytes(original + b"\0")
    run(
        "ChangedExport",
        copies,
        area_copy,
        args.remote_preservation,
        args.pins,
        False,
        "actual exported archive differs",
    )
    path.write_bytes(original)
    remote = output / "ChangedRemoteProof.json"
    remote.write_bytes(args.remote_preservation.read_bytes() + b" ")
    run(
        "ChangedRemoteProof",
        copies,
        area_copy,
        remote,
        args.pins,
        False,
        "evidence hash differs: remote_preservation",
    )
    report = {
        "schema": 1,
        "kind": "real process independent native-measurement admission and immutable-failure/source/export refusals",
        "checks": tests,
        "total": len(tests),
        "passed": len(tests),
        "source_pins_sha256": sha256(args.pins.read_bytes()).hexdigest(),
        "tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "native_calls": 0,
        "raw_CAD_published": False,
        "negative_copies": "private external temporary copies only",
        "tail_grammar_qualified": False,
    }
    payload = encoded(report)
    (output / "ProcessReport.json").write_bytes(payload)
    print(
        json.dumps(
            {
                "process_report_sha256": sha256(payload).hexdigest(),
                "total": len(tests),
                "passed": len(tests),
                "tail_grammar_qualified": False,
            }
        )
    )


if __name__ == "__main__":
    main()
