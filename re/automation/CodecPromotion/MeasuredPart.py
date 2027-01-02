# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

import hashlib
import json
import re
import subprocess


ENVELOPE_LIMIT = 1024 * 1024


def requires_measurement(contract):
    return (contract["mode"] == "writer" and contract.get("writer_stage", "public") == "public"
            and contract["target_suffix"].casefold() == ".sldprt")


def validate_measurement(measurement):
    if not isinstance(measurement, dict) or set(measurement) != {
        "file", "sha256", "output_basename", "native_locator", "archive_sha256",
    }:
        raise ValueError("public SOLIDWORKS part qualification requires a pinned native measurement and destination")
    for key in ("sha256", "archive_sha256"):
        value = measurement[key]
        if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
            raise ValueError("expected a SHA-256 pin for the native measurement and archive")
    basename = measurement["output_basename"]
    if (not isinstance(basename, str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_ .-]{0,119}\.sldprt", basename, re.IGNORECASE)
            or measurement["native_locator"] != "C:\\KitSdkCandidates\\" + basename):
        raise ValueError("the measured locator must use the exact qualification basename under C:\\KitSdkCandidates")


def read_committed_envelope(root, measurement):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], timeout=30)

    blob = git("rev-parse", "--verify", "HEAD:" + measurement["file"]).decode().strip()
    if int(git("cat-file", "-s", blob)) > ENVELOPE_LIMIT:
        raise ValueError("native measurement envelope exceeds the CLI input limit")
    return git("cat-file", "blob", blob)


def read_workspace_envelope(root, measurement):
    path = (root / measurement["file"]).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("native measurement envelope must be a regular file in the checkout")
    with path.open("rb") as source:
        return source.read(ENVELOPE_LIMIT + 1)


def probe_inputs(measurement, data, envelope_path):
    if len(data) > ENVELOPE_LIMIT or hashlib.sha256(data).hexdigest() != measurement["sha256"]:
        raise ValueError("native measurement envelope size or hash differs from its pin")
    envelope = json.loads(data)
    if (not isinstance(envelope, dict) or set(envelope) != {"written_at", "receipt"}
            or type(envelope["written_at"]) is not int or not 0 <= envelope["written_at"] <= 0xFFFFFFFF
            or not isinstance(envelope["receipt"], dict)):
        raise ValueError("expected the measured archive creation epoch and native receipt")
    builds = envelope["receipt"].get("builds")
    if not isinstance(builds, list):
        raise ValueError("native measurement envelope requires build evidence")
    pin = measurement["archive_sha256"]
    rows = [row for row in builds if isinstance(row, dict) and row.get("candidate_sha256") == pin]
    if len(rows) != 1 or type(rows[0].get("bytes")) is not int or rows[0]["bytes"] <= 0:
        raise ValueError("expected a unique matching native measurement build with an archive length")
    return {"basename": measurement["output_basename"], "envelope": str(envelope_path),
            "archive_sha256": pin, "archive_bytes": rows[0]["bytes"]}


def stage_envelope(measurement, data, path, probe_path):
    inputs = probe_inputs(measurement, data, probe_path)
    path.write_bytes(data)
    path.chmod(0o644)
    return inputs
