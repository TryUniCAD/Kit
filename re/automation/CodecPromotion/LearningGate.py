# SPDX-License-Identifier: MIT

import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from InferenceHoldoutGate import SCOPE, HOLDOUT_LINEAGE, DISCOVERY_LINEAGE, sample
from Records import canonical

AUTOMATION = Path(__file__).resolve().parents[1]


def schedule(gate, case):
    rows = []
    inputs = {}
    provenance = {}
    for index, (quantity, field) in enumerate(((0.125125, 125.125), (0.987875, 987.875), (1.312375, 1312.375))):
        held = index == 2
        if case == "power":
            quantity = (2, 3, 5)[index]
            field = quantity ** 2
        if held and case == "refuted":
            field += 1
        if held and case == "near":
            field += 0.00001
        if held and case == "repeat":
            quantity, field = 0.125125, 125.125
        identity = f"{case}-{index}"
        row, stream, proof = sample(identity, "holdout" if held else "discovery",
                                    HOLDOUT_LINEAGE if held else DISCOVERY_LINEAGE,
                                    bytes(index), quantity, field,
                                    FieldCount=2 if case == "ambiguous" else 1)
        rows.append(row)
        inputs[identity] = gate.bind(identity, stream)
        provenance[identity] = proof
    plan = {"inference_version": 1, "scope": SCOPE, "quantity": "length",
            "provenance": {"inputs": provenance}, "observations": rows,
            "encodings": {"learn": "m"}, "confounds": [], "tolerance": 1e-6 if case == "near" else 0}
    if case == "supplied":
        plan["encodings"] = [{"type": "f64", "endian": "little", "unit": "m", "scale": 1000, "offset": 0}]
    if case == "power":
        plan["encodings"]["wire"] = {"type": "f64", "endian": "little"}
    inputs["plan"] = gate.bind(case + "-plan", canonical(plan).encode())
    job = {"id": case, "kind": "inference.fields", "options": {"scope": SCOPE},
           "rule_version": "learn@1", "tool_version": "encoder-process@1", "max_attempts": 1, "inputs": inputs}
    gate.controller("submit", gate.write(case + ".json", job))


def exercise_learning(gate):
    cases = {"supplied": "requires automatic search", "power": "", "automatic": "", "ambiguous": "refuted inference", "refuted": "refuted inference",
             "repeat": "new held-out", "near": "exact field predictions"}
    for case in cases:
        schedule(gate, case)
    statuses = gate.run()
    for case, refusal in cases.items():
        command = [sys.executable, str(AUTOMATION / "LearnEncoder.py"), "--store", str(gate.store),
                   "--scope", SCOPE, "--job", case, "--receipt", statuses[case]["receipt"]]
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        if refusal:
            if result.returncode != 1 or refusal not in result.stderr or result.stdout:
                raise RuntimeError(f"unexpected {case} outcome: {result}")
            continue
        if result.returncode:
            raise RuntimeError(result.stderr)
        rule = result.stdout
        if case == "automatic":
            automatic = rule
        probe = rule + "\nimport sys\nsys.stdout.buffer.write(encode_field({'length': 3.141625}))"
        if case == "power":
            probe = probe.replace("3.141625", "11")
        actual = subprocess.check_output([sys.executable, "-I", "-c", probe], timeout=30)
        if actual != struct.pack("<d", 121 if case == "power" else 3141.625):
            raise RuntimeError("fresh model prediction differs from independent control")
    binding = {"job": "automatic", "receipt": statuses["automatic"]["receipt"]}
    exercise_builder(gate, binding, automatic)
    return binding, automatic


def exercise_builder(gate, binding, rule):
    # Synthetic envelope shapes exercise request assembly only. They never enter native qualification.
    work = gate.directory
    repo = work / "builder"
    repo.mkdir()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True, timeout=30).strip()

    git("init", "-q")
    (repo / "re").mkdir()
    (repo / "re/Field.md").write_text("Synthetic field control")
    cases = []
    first = "/document/feature_timeline/$tuple/0/"
    later = "/document/feature_timeline/$tuple/1/"
    for index in range(3):
        path = f"re/example{index}.json"
        envelope = f"re/build{index}.json"
        (repo / path).write_text(json.dumps({"dimension": index}))
        pin = hashlib.sha256(f"output{index}".encode()).hexdigest()
        (repo / envelope).write_text(json.dumps({"written_at": 1, "receipt": {"builds": [
            {"candidate_sha256": pin, "bytes": 1}]}}))
        basename = f"example{index}.sldprt"
        cases.append({"file": path, "expect": {first + "kind/value": "sketch", first + "id": "profile",
                      first + "suppressed": False, first + "definition/width": 5,
                      "/document/parameters/length": index},
                      "native_measurement": {"file": envelope, "output_basename": basename,
                      "native_locator": "C:\\KitSdkCandidates\\" + basename, "archive_sha256": pin}})
    composed = cases.pop()
    composed["expect"].update({later + "id": "boss", later + "kind/value": "extrusion",
                               later + "suppressed": False, later + "input_feature_ids/$tuple/0": "profile"})
    git("add", "re")
    git("-c", "user.name=Process", "-c", "user.email=process@example.invalid", "commit", "-qm", "Pin controls")
    spec = {"name": "FieldControl", "scope": SCOPE, "base": git("rev-parse", "HEAD"),
            "reference": "re/Field.md", "modules": ["src/convert/Formats/Control.py"],
            "cases": cases, "composed_cases": [composed], "learn": binding}
    inputs = gate.write("LearnInputs.json", spec)
    output = work / "LearnRequest.json"
    subprocess.run([sys.executable, str(AUTOMATION / "BuildWriterRequest.py"), "--root", str(repo),
                    "--store", str(gate.store), "--inputs", str(inputs), "--output", str(output)],
                   check=True, timeout=60)
    request = json.loads(output.read_bytes())
    if request["rule"] != rule or request["learn"] != binding:
        raise RuntimeError("request lost the learned rule or evidence binding")
