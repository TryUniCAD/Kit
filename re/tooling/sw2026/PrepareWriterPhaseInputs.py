from argparse import ArgumentParser
import os
from pathlib import Path, PureWindowsPath
from re import fullmatch
from tempfile import TemporaryDirectory

from PrepareWriterMeasurementRequest import (
    EXPECTATION_LIMIT,
    ROOT,
    candidate_evidence,
    read_expectations,
)
from ApplicationWorkers.ApplicationProtocol import exclusive_rename, sync_directory
from EncoderRoundTrip.Artifacts import (
    DOCUMENT_LIMIT,
    NATIVE_LIMIT,
    canonical_json,
    digest,
    exists,
    read_record,
    require_directory,
    write_artifact,
)
from NativeAcceptance.Records import ReadBytes
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath


def check_directories(path):
    for directory in reversed(path.parents):
        require_directory(directory)


def require_sha256(value, label):
    if type(value) is not str or not fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError(f"{label} requires a lowercase SHA-256 pin")


def verify(payload, sha256, label):
    require_sha256(sha256, label)
    if not payload or digest(payload) != sha256:
        raise ValueError(f"{label} is empty or differs from its SHA-256 pin")
    return payload


def read_artifact(bundle, pin, name, limit):
    if type(pin) is not dict or set(pin) != {"path", "sha256", "bytes"} or pin["path"] != name:
        raise ValueError(f"invalid artifact pin for {name}")
    raw = verify(ReadBytes(bundle / name, limit), pin["sha256"], name)
    if type(pin["bytes"]) is not int or len(raw) != pin["bytes"]:
        raise ValueError(f"{name} differs from its byte count")
    return raw


def verify_bundle(bundle, request_sha256, expectations, expectations_sha256):
    check_directories(bundle)
    require_directory(bundle)
    request_path = bundle / "MeasurementRequest.json"
    request = read_record(verify(ReadBytes(request_path, EXPECTATION_LIMIT), request_sha256, "measurement request"))
    if (
        set(request) != {"schema", "stage", "native_locator", "written_at", "expectations", "preparation"}
        or request["schema"] != "kit.sw2026.owner-measurement-request.v1"
        or request["stage"] != "awaiting_native_measurement"
    ):
        raise ValueError("expected an offline owner measurement request awaiting native measurement")

    locator = RequirePartPath(request["native_locator"], request["written_at"]).PathName
    native_path = Path(locator)
    if not native_path.is_absolute() or exists(native_path) or native_path.is_relative_to(bundle):
        raise ValueError("encoded candidate locator must be absolute, absent and outside the bundle")
    for directory in reversed(native_path.parents):
        if exists(directory):
            require_directory(directory)
    if expectations.is_relative_to(bundle):
        raise ValueError("supply the independent expectations file outside the bundle")
    check_directories(expectations)
    raw_expected, expected, reserved = read_expectations(expectations, PureWindowsPath(locator))
    verify(raw_expected, expectations_sha256, "independent expectations")
    if canonical_json(request["expectations"]) != canonical_json(expected):
        raise ValueError("request expectations differ from independent expectations")

    pins = request["preparation"]
    if type(pins) is not dict or set(pins) != {"candidate", "manifest", "neutral", "expectations"}:
        raise ValueError("request requires candidate, manifest, neutral and expectations pins")
    if raw_expected != read_artifact(bundle, pins["expectations"], "Expectations.json", EXPECTATION_LIMIT):
        raise ValueError("bundled expectations differ from independent expectations")
    neutral = read_artifact(bundle, pins["neutral"], "Neutral.json", DOCUMENT_LIMIT)
    manifest = read_artifact(bundle, pins["manifest"], "Candidate.json", EXPECTATION_LIMIT)
    candidate_path = bundle / native_path.name
    if PureWindowsPath(candidate_path) in reserved:
        raise ValueError("staged candidate must use a separate path from measurement locators")
    candidate = read_artifact(bundle, pins["candidate"], native_path.name, NATIVE_LIMIT)
    rebuilt, rebuilt_manifest = candidate_evidence(neutral, expected, locator, request["written_at"])
    if rebuilt != candidate or canonical_json(read_record(manifest)) != canonical_json(rebuilt_manifest):
        raise ValueError("candidate archive or manifest differs from offline regeneration")
    return request, candidate_path


def pinned_control(role, expected, bundle):
    control = Path(expected["native_locator"])
    if not control.is_absolute() or control.is_relative_to(bundle):
        raise ValueError(f"{role} requires an absolute Windows control path outside the bundle")
    check_directories(control)
    raw = verify(ReadBytes(control, NATIVE_LIMIT), expected["sha256"], role)
    return {"path": str(control), "sha256": expected["sha256"], "bytes": len(raw)}


def phase_material(bundle, request_sha256, expectations, expectations_sha256, executable, executable_sha256):
    if os.name != "nt":
        raise ValueError("phase preparation requires the Windows paths used by the observer")
    bundle, expectations, executable = (
        Path(os.path.abspath(path)) for path in (bundle, expectations, executable)
    )
    request, candidate_path = verify_bundle(bundle, request_sha256, expectations, expectations_sha256)
    expected = request["expectations"]
    original = pinned_control("original control", expected["control"], bundle)
    edited = pinned_control("edited control", expected["edited_control"], bundle)
    if executable.suffix.casefold() != ".exe" or executable.is_relative_to(bundle):
        raise ValueError("supply a separate SOLIDWORKS executable path")
    check_directories(executable)
    verify(ReadBytes(executable, NATIVE_LIMIT), executable_sha256, "SOLIDWORKS executable")
    observer_sha256 = digest(ReadBytes(Path(__file__).with_name("ObserveEncoderRoundTrip.py"), EXPECTATION_LIMIT))
    candidate_pin = request["preparation"]["candidate"]
    candidate = {**candidate_pin, "path": str(candidate_path)}
    edit_depth_m = expected["edit"]["value_mm"] * 0.001
    phases = (
        ("ControlBefore", original, None),
        ("EditControl", edited, None),
        ("CandidateGenerated", candidate, edit_depth_m),
        ("ControlAfter", original, None),
    )
    payloads = {}
    for role, source, edit in phases:
        phase = {
            "role": role,
            "operation": "measure",
            "source": source["path"],
            "source_sha256": source["sha256"],
            "edit_depth_m": edit,
            "executable": str(executable),
            "executable_sha256": executable_sha256,
        }
        payloads[role] = canonical_json(phase)
    record = {
        "schema": "kit.sw2026.owner-measurement-phase-inputs.v1",
        "stage": "awaiting_native_measurement",
        "custody": {
            "bundle": str(bundle),
            "request_sha256": request_sha256,
            "preparation": request["preparation"],
            "expectations_path": str(expectations),
            "expectations_sha256": expectations_sha256,
            "observer_sha256": observer_sha256,
        },
        "candidate": {
            **candidate,
            "native_locator": request["native_locator"],
            "written_at": request["written_at"],
            "offline_regeneration": "byte_identical",
        },
        "controls": {"original": original, "edited": edited},
        "expected_depths_mm": {"initial": expected["initial_depth_mm"], "edited": expected["edit"]["value_mm"]},
        "phase_requests": {
            role: {"path": role + ".json", "sha256": digest(payload), "bytes": len(payload)}
            for role, payload in payloads.items()
        },
        "write_verification": {"status": "pending", "candidate_reopen": "awaiting_saved_derivative"},
    }
    return record, payloads


def prepare_phases(bundle, request_sha256, expectations, expectations_sha256, executable, executable_sha256, output):
    if os.name != "nt":
        raise ValueError("phase preparation requires the Windows paths used by the observer")
    bundle, expectations, executable, output = (
        Path(os.path.abspath(path)) for path in (bundle, expectations, executable, output)
    )
    if exists(output):
        raise FileExistsError("phase output already exists")
    if output.is_relative_to(ROOT / "src") or output.is_relative_to(bundle):
        raise ValueError("phase output must be outside the source tree and owner bundle")
    check_directories(output)
    record, payloads = phase_material(
        bundle, request_sha256, expectations, expectations_sha256, executable, executable_sha256,
    )
    if Path(record["candidate"]["native_locator"]).is_relative_to(output):
        raise ValueError("phase output must exclude the encoded candidate locator")
    with TemporaryDirectory(prefix=".writer-phases-", dir=output.parent) as temp:
        staging = Path(temp) / "phases"
        staging.mkdir()
        for role, payload in payloads.items():
            write_artifact(staging, role + ".json", payload)
        pin = write_artifact(staging, "PhaseInputs.json", canonical_json(record))
        sync_directory(staging)
        exclusive_rename(staging, output)
        sync_directory(output.parent)
    return pin


def main(argv=None):
    parser = ArgumentParser(description="Verify a SOLIDWORKS owner bundle and prepare offline observation phase inputs")
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--request-sha256", required=True)
    parser.add_argument("--expectations", type=Path, required=True)
    parser.add_argument("--expectations-sha256", required=True)
    parser.add_argument("--executable", type=Path, required=True, help="path to the SOLIDWORKS executable")
    parser.add_argument("--executable-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        pin = prepare_phases(**vars(args))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(canonical_json(pin).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
