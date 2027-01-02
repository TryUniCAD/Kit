import argparse
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path


def check_fields(record, expected):
    for key, value in expected.items():
        if json.dumps(record[key], sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError(f"synthetic evidence mismatch for {key}")


def pinned(path, digest, limit):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit or sha256(data).hexdigest() != digest:
        raise ValueError(f"size or digest mismatch for {path.name}")
    return data


def invoke(script, arguments, payload=b""):
    result = subprocess.run(
        [sys.executable, "-I", "-B", script, *arguments],
        input=payload,
        capture_output=True,
        timeout=360,
        check=False,
    )
    if result.returncode or result.stderr:
        raise ValueError(
            f"{script.name} refused: {result.stderr.decode(errors='replace')[:2048]}"
        )
    return result.stdout


def verify(options):
    packet = pinned(options.packet, options.packet_sha256, 1048576)
    arguments = pinned(options.arguments, options.arguments_sha256, 65536)
    report = json.loads(
        invoke(
            options.accounting,
            [
                "--packet",
                options.packet,
                "--packet-sha256",
                options.packet_sha256,
                "--arguments",
                options.arguments,
                "--arguments-sha256",
                options.arguments_sha256,
            ],
        )
    )
    record = json.loads(packet)
    expected = {
        "packet_sha256": options.packet_sha256,
        "arguments_sha256": options.arguments_sha256,
        "stock_verified": True,
        "comparison": "synthetic_match_only",
        "attempt_id": record["attempt_id"],
        "packet_attempt_id": record["attempt_id"],
        "owner_session_id": record["owner_session_id"],
        "packet_owner_session_id": record["owner_session_id"],
        "synthetic_returned_rows": 6,
        "decisions": len(record["decisions"]),
        "numeric_checks": record["total_numeric_checks"],
        "retained_files": len(record["files"]),
        "synthetic": True,
        "stage": "packing_held",
        "capture_authorized": False,
        "write_verification": {"status": "pending"},
        "authority_created": False,
        "receipt_issued": False,
        "measurement_issued": False,
        "published": False,
        "accepted": 0,
        "native_calls": 0,
        "paid_calls": 0,
        "unseen": 0,
        "original_retries": 0,
    }
    check_fields(report, expected)
    check_fields(
        record,
        {
            "schema": "private.synthetic.portable-six-role-packing-input.v1",
            "phase_order": [
                "ControlBefore",
                "EditControl",
                "CandidateGenerated",
                "ControlAfter",
                "CandidateReopen",
                "FinalControl",
            ],
            "reconciliation": "six_returned_charges_matched",
            "outstanding_codes": [
                "known_oracle_identity_missing",
                "independent_native_capture_missing",
                "six_phase_attestation_route_missing",
                "owner_attestation_review_pending",
            ],
            "native_measurements": 0,
            "native_qualification": "pending",
            "owner_review": "pending",
            "vendor_loadable": False,
            "application_usable": False,
            **{
                key: expected[key]
                for key in (
                    "synthetic",
                    "stage",
                    "capture_authorized",
                    "write_verification",
                    "authority_created",
                    "receipt_issued",
                    "measurement_issued",
                    "published",
                    "accepted",
                    "unseen",
                    "original_retries",
                )
            },
        },
    )
    if not record["packing_holds"]:
        raise ValueError("missing legacy packing hold")
    fields = json.loads(arguments)
    if not isinstance(fields, list) or not all(
        isinstance(item, str) for item in fields
    ):
        raise ValueError("expected portable argument list")
    response = invoke(options.packer, ["check", *fields], packet)
    if (
        response.decode().strip()
        != "synthetic structural match only, packing held " + options.packet_sha256
    ):
        raise ValueError("portable reconstruction mismatch")
    return dict(
        expected,
        outstanding_codes=record["outstanding_codes"],
        packing_holds=record["packing_holds"],
        state_count=record["state_count"],
    )


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("packer", "accounting", "packet", "arguments"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("packet", "arguments"):
        parser.add_argument("--" + name + "-sha256", required=True)
    options = parser.parse_args()
    try:
        print(json.dumps(verify(options), indent=2))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
    ) as error:
        print("packing held:", error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
