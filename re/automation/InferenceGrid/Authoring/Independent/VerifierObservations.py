# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

import math
from hashlib import sha256

import json

from OperationFields import Require
from ReplayRetained import ReadBytes, Result
from Records import digest


def PinSamples(row, samples):
    run, identity, _, history = row
    result = Result(run / "Store", history["jobs"][0], "capture.catalogue.solidworks.batch")
    proof = result["result"]["records"]["cases"][identity]
    bundle = result["output_artifacts"][proof["bundle_artifact"]]["sha256"]
    checkpoint, = {s["checkpoint"] for s in samples}
    path, = (run / "NativeCheckpoints").glob("*/" + checkpoint + ".json")
    record = json.loads(ReadBytes(path))
    Require(digest(record) == checkpoint, "checkpoint changed during provenance lookup")
    name, = [n for n in record["files"] if n.endswith("/measurements.json")]
    measurement = (run / record["capture"] / name).resolve(strict=True)
    Require(measurement.is_relative_to(run.resolve()), "measurement path escaped run")
    pin = record["files"][name]
    Require(sha256(ReadBytes(measurement)).hexdigest() == pin, "measurement digest changed")
    for sample in samples:
        sample["measurement"] = dict(path=str(measurement), sha256=pin)
        sample["bundle"] = dict(sha256=bundle, member=sample["file"])


def VerifiedObservations(measurements, names):
    obs = measurements["observations"]
    before, after = (obs["healthy_control_" + k] for k in ("before", "after"))
    Require(measurements["application"] == "SOLIDWORKS 2026" and not measurements["errors"]
            and measurements["authoring_process_id"] != measurements["reopen_process_id"]
            and before["native_sha256"] == after["native_sha256"] ==
            "d1bbca099ccac1330024619390df3c6b76320a6a6c281a5009578b2fb63e7408"
            and before["body_count"] == after["body_count"] == 1
            and math.isclose(before["volume_mm3"], after["volume_mm3"], rel_tol=1e-10)
            and math.dist(before["center_of_mass_mm"], after["center_of_mass_mm"]) < 1e-7,
            "independent reopen or stock control missing")
    saves = measurements["saves"]
    Require(len(saves) == len(names) and set(names) == {s["file"] for s in saves}
            == set(obs["reopened_files"]), "incomplete operation roster")
    return obs
