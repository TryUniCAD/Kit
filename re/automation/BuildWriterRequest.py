# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from CodecPromotion.Contract import relative, validate
from CodecPromotion.MeasuredPart import ENVELOPE_LIMIT, probe_inputs, validate_measurement
from InferenceInputs import checksum, parse_metadata, read_file
from Records import label


ROOT = Path(__file__).resolve().parents[2]
REQUEST_LIMIT = 128 * 1024
SAMPLE_LIMIT = 128 * 1024 * 1024


def git(root, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        stderr=subprocess.DEVNULL,
        timeout=30,
    )


def head(root):
    return git(root, "rev-parse", "--verify", "HEAD").decode("ascii").strip()


def committed_blob(root, base, path):
    entry = git(root, "ls-tree", "-z", "--full-tree", base, "--", path)
    if not entry:
        raise ValueError(f"file is absent from the pinned revision: {path}")
    header, _, name = entry.partition(b"\t")
    mode, kind, oid = header.split()
    if mode not in {b"100644", b"100755"} or kind != b"blob" or name != path.encode("ascii") + b"\0":
        raise ValueError(f"expected a committed regular file: {path}")
    return oid.decode("ascii")


def read_blob(root, base, path, limit):
    oid = committed_blob(root, base, path)
    if int(git(root, "cat-file", "-s", oid)) > limit:
        raise ValueError(f"committed file exceeds {limit} bytes: {path}")
    return git(root, "cat-file", "blob", oid)


def build_case(root, base, case):
    if not isinstance(case, dict) or set(case) != {"file", "expect", "native_measurement"}:
        raise ValueError("each case requires file, expect, and native_measurement")
    path = relative(case["file"])
    choice = case["native_measurement"]
    if not isinstance(choice, dict) or set(choice) != {
        "file", "output_basename", "native_locator", "archive_sha256",
    }:
        raise ValueError("supply the envelope path, exact destination, and measured archive digest")
    envelope_path = relative(choice["file"])
    allowed = ("re/", "examples/", "tests/")
    if not path.startswith(allowed) or not envelope_path.startswith(allowed) or not envelope_path.endswith(".json"):
        raise ValueError("samples and JSON envelopes must be under re/, examples/, or tests/")
    envelope = read_blob(root, base, envelope_path, ENVELOPE_LIMIT)
    measurement = {**choice, "sha256": hashlib.sha256(envelope).hexdigest()}
    validate_measurement(measurement)
    parse_metadata(envelope)
    probe_inputs(measurement, envelope, envelope_path)
    sample_pin = hashlib.sha256(read_blob(root, base, path, SAMPLE_LIMIT)).hexdigest()
    return {"file": path, "sha256": sample_pin, "expect": case["expect"], "native_measurement": measurement}


def build_request(root, spec, *, store=None):
    fields = {"name", "base", "scope", "reference", "rule", "modules", "cases", "composed_cases", "discovery_sha256"}
    if "learn" in spec:
        from LearnEncoder import from_receipt

        if set(spec) != (fields - {"rule", "discovery_sha256"}) | {"learn"}:
            raise ValueError("learn replaces both rule and discovery_sha256")
        rule, sources = from_receipt(store, spec["learn"], spec["scope"])
        spec = {**spec, "rule": rule, "discovery_sha256": sorted(sources)}
        fields.add("learn")
    if set(spec) != fields or not isinstance(spec["name"], str) or not re.fullmatch("[A-Z][A-Za-z]{3,18}", spec["name"]):
        raise ValueError("invalid writer request inputs or patch name")
    base = head(root)
    if spec["base"] != base:
        raise ValueError("input base differs from the research checkout")
    label(spec["scope"])
    if not isinstance(spec["rule"], str) or not 1 <= len(spec["rule"].strip()) <= 3200:
        raise ValueError("supply a bounded independently documented format rule")
    note = relative(spec["reference"])
    if not note.startswith("re/") or not note.endswith(".md"):
        raise ValueError("cite a tracked format research note from the pinned revision")
    committed_blob(root, base, note)
    modules = spec["modules"]
    if not isinstance(modules, list) or not 1 <= len(modules) <= 12 or not all(isinstance(path, str) for path in modules) or len(set(modules)) != len(modules):
        raise ValueError("select one to twelve distinct codec modules")
    for path in modules:
        if not relative(path).startswith(("src/convert/adapters/", "src/convert/Formats/")) or not path.endswith(".py"):
            raise ValueError("only production codec modules may be proposed")
    discovery = spec["discovery_sha256"]
    if not isinstance(discovery, list) or not discovery:
        raise ValueError("supply the discovery sample digest roster")
    pins = {checksum(pin) for pin in discovery}
    cases = spec["cases"]
    if not isinstance(cases, list) or not 2 <= len(cases) <= 16:
        raise ValueError("require two to sixteen independent qualification cases")
    Composed = spec["composed_cases"]
    if not isinstance(Composed, list) or not 1 <= len(Composed) <= 16:
        raise ValueError("require one to sixteen composed cases")
    contract = {
        "mode": "writer", "writer_stage": "public", "target_suffix": ".sldprt",
        "cases": [build_case(root, base, case) for case in cases],
        "composed_cases": [build_case(root, base, case) for case in Composed],
    }
    validate(contract, pins)
    request = {key: spec[key] for key in ("name", "base", "scope", "reference", "rule", "modules")}
    if "learn" in spec:
        request["learn"] = spec["learn"]
    payload = (json.dumps({**request, "contract": contract}, indent=2, allow_nan=False) + "\n").encode("utf-8")
    if len(payload) > REQUEST_LIMIT:
        raise ValueError("assembled writer request exceeds the codec-patch input limit")
    return base, payload


def main():
    parser = argparse.ArgumentParser(description="Build an offline measured writer request for codec-patch.", allow_abbrev=False)
    parser.add_argument("--store", type=Path, help="Controller store for receipt-bound encoder learning")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        spec = parse_metadata(read_file(args.inputs, REQUEST_LIMIT))
        base, payload = build_request(args.root, spec, store=args.store)
        with TemporaryDirectory(dir=args.output.parent) as directory:
            staged = Path(directory) / "request.json"
            staged.write_bytes(payload)
            if head(args.root) != base:
                raise ValueError("checkout revision changed during request assembly")
            os.link(staged, args.output)
        print(json.dumps({"base": base, "request_sha256": hashlib.sha256(payload).hexdigest()}))
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"writer request refused: {error}\n")


if __name__ == "__main__":
    main()
