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
        description="Run ACT audit CLI repeat and integrity refusal checks against actual saved archives"
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external process output")
    output.mkdir()
    verify = Path(__file__).with_name("Verify.py")
    pins = json.loads(args.pins.read_bytes())
    tests = []

    def run(name, case_root, pin_path, success, reason):
        destination = output / (name + "Output")
        command = [
            sys.executable,
            str(verify),
            "--root",
            str(case_root),
            "--reader-root",
            str(args.reader_root.resolve()),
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
            raise ValueError("ACT audit CLI process check failed " + name)

    run("PinnedRepeat", root, args.pins, True, "accepted pinned reader and native data")
    wrong = dict(pins)
    wrong["reader_sources"] = dict(pins["reader_sources"])
    path = next(iter(wrong["reader_sources"]))
    wrong["reader_sources"][path] = "0" * 64
    wrong_path = output / "WrongSourcePins.json"
    wrong_path.write_bytes(encoded(wrong))
    run(
        "WrongSourcePin",
        root,
        wrong_path,
        False,
        "reader source hashes differ from accepted pins",
    )
    private = output / "IntegrityInputs"
    for name in [*pins["truths"], *pins["inputs"]]:
        destination = private / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, destination)
    truth_path = private / next(iter(pins["truths"]))
    original = truth_path.read_bytes()
    truth_path.write_bytes(original + b" ")
    run(
        "ChangedNativeTruth",
        private,
        args.pins,
        False,
        "native ground truth hashes differ from accepted pins",
    )
    truth_path.write_bytes(original)
    input_path = private / next(iter(pins["inputs"]))
    original = input_path.read_bytes()
    input_path.write_bytes(original + b"\0")
    run("ChangedNativeInput", private, args.pins, False, "native input hash differs")
    input_path.write_bytes(original)
    report = {
        "schema": 1,
        "kind": "real archive CLI process integration and integrity refusals",
        "checks": tests,
        "total": len(tests),
        "passed": len(tests),
        "source_pins_sha256": sha256(args.pins.read_bytes()).hexdigest(),
        "tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "private_tamper_inputs": "external temporary inputs only; no mutated archive is accepted or published",
        "native_calls": 0,
    }
    payload = encoded(report)
    (output / "ProcessReport.json").write_bytes(payload)
    print(
        json.dumps(
            {
                "process_report_sha256": sha256(payload).hexdigest(),
                "total": len(tests),
                "passed": len(tests),
            }
        )
    )


if __name__ == "__main__":
    main()
