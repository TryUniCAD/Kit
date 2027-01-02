from argparse import ArgumentParser
from json import dumps
from math import isclose, isfinite
from pathlib import Path, PureWindowsPath
from re import fullmatch
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re" / "automation"), str(ROOT / "re")]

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
from tooling.sw2026.PreparePlainPartEvidence import construct
from EncoderRoundTrip.Solidworks import prepare_generation_input
from EncoderRoundTrip.Source import encode_writer_input
from NativeAcceptance.Records import ReadBytes
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Preparation.PlanPartWrite import PlanPartWrite
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from interchange.document.Models.DocumentModel import CadDocument


EXPECTATION_LIMIT = 64 * 1024


def control_pin(record):
    if type(record) is not dict or set(record) != {"native_locator", "sha256"}:
        raise ValueError("each control requires a native_locator and sha256")
    locator, sha256 = record["native_locator"], record["sha256"]
    if type(locator) is not str:
        raise ValueError("control locator must be a Windows part path")
    RequirePartPath(locator, 0)
    if type(sha256) is not str or not fullmatch(r"[a-f0-9]{64}", sha256):
        raise ValueError("control SHA-256 must contain 64 lowercase hexadecimal digits")
    return PureWindowsPath(locator)


def read_expectations(path, locator):
    raw = ReadBytes(path, EXPECTATION_LIMIT)
    record = read_record(raw)
    if set(record) != {"control", "edited_control", "initial_depth_mm", "edit"}:
        raise ValueError("expectations require control, edited_control, initial_depth_mm and edit")
    control = control_pin(record["control"])
    edited = control_pin(record["edited_control"])
    if len({locator, control, edited}) != 3:
        raise ValueError("candidate and both controls require distinct Windows locators")
    if record["control"]["sha256"] == record["edited_control"]["sha256"]:
        raise ValueError("controls require distinct pinned bytes")
    initial = record["initial_depth_mm"]
    if type(initial) not in (int, float) or not isfinite(initial) or initial <= 0:
        raise ValueError("initial_depth_mm must be a finite positive number")
    if type(record["edit"]) is not dict:
        raise ValueError("edit requires exactly dimension and value_mm")
    return raw, record, {locator, control, edited}


def candidate_evidence(raw_neutral, expected, native_locator, written_at):
    document = CadDocument.from_dict(read_record(raw_neutral))
    if document.source.format_id == KPartFormatId:
        raise ValueError("measurement preparation requires authored neutral input")
    encode_writer_input(document)
    settings = {"native_locator": native_locator, "written_at": written_at}
    prepared = prepare_generation_input(document, **settings)
    depth_m = PlanPartWrite(prepared).DepthValue
    if not isclose(depth_m, expected["initial_depth_mm"] * 0.001, rel_tol=1e-12):
        raise ValueError("initial depth differs from its independent expectation")
    prepare_generation_input(document, expected["edit"], **settings)
    candidate = construct(prepared, native_locator, written_at)
    archive = candidate.BytesValue
    if not 1 <= len(archive) <= NATIVE_LIMIT:
        raise ValueError("prepared candidate exceeds the native artifact byte limit")
    archive_sha256 = digest(archive)
    if archive_sha256 in {expected["control"]["sha256"], expected["edited_control"]["sha256"]}:
        raise ValueError("candidate bytes must differ from both independently pinned controls")
    manifest = {
        "schema": "kit.sw2026.plain-part-measurement-input.v1",
        "stage": "awaiting_native_measurement",
        "neutral_sha256": digest(raw_neutral),
        "archive_sha256": archive_sha256,
        "archive_bytes": len(archive),
        "runtime_input_reads": 0,
        "native_locator": native_locator,
        "written_at": written_at,
        "streams": {name: [len(data), digest(data)] for name, data in candidate.StreamsValue.items()},
    }
    return archive, manifest


def prepare_request(neutral, expectations, native_locator, written_at, output):
    locator = PureWindowsPath(RequirePartPath(native_locator, written_at).PathName)
    if exists(output):
        raise FileExistsError("request output already exists")
    output = output.resolve()
    if output.is_relative_to(ROOT / "src"):
        raise ValueError("request output must be a fresh directory outside the source tree")
    require_directory(output.parent)
    raw_expectations, expected, reserved_paths = read_expectations(expectations, locator)
    if PureWindowsPath(output / locator.name) in reserved_paths:
        raise ValueError("staged candidate must use a separate path from measurement locators")

    raw_neutral = ReadBytes(neutral, DOCUMENT_LIMIT)
    archive, manifest = candidate_evidence(raw_neutral, expected, native_locator, written_at)
    manifest_bytes = (dumps(manifest, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

    with TemporaryDirectory(prefix=".writer-measurement-", dir=output.parent) as temp:
        bundle = Path(temp) / "bundle"
        bundle.mkdir()
        request = {
            "schema": "kit.sw2026.owner-measurement-request.v1",
            "stage": manifest["stage"],
            "native_locator": native_locator,
            "written_at": written_at,
            "expectations": expected,
            "preparation": {
                "candidate": write_artifact(bundle, locator.name, archive),
                "manifest": write_artifact(bundle, "Candidate.json", manifest_bytes),
                "neutral": write_artifact(bundle, "Neutral.json", raw_neutral),
                "expectations": write_artifact(bundle, "Expectations.json", raw_expectations),
            },
        }
        artifact = write_artifact(bundle, "MeasurementRequest.json", canonical_json(request))
        sync_directory(bundle)
        exclusive_rename(bundle, output)
        sync_directory(output.parent)
    return artifact


def main(argv=None):
    parser = ArgumentParser(description="Prepare an offline SOLIDWORKS owner measurement request")
    parser.add_argument("--neutral", required=True, type=Path)
    parser.add_argument("--expectations", required=True, type=Path)
    parser.add_argument("--native-locator", required=True)
    parser.add_argument("--written-at", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        artifact = prepare_request(**vars(args))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(canonical_json(artifact).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
