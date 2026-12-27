# SPDX-License-Identifier: MIT
import argparse
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("run the exercise without Python optimization")
parser = argparse.ArgumentParser(
    description="Exercise offline writer evidence using synthetic process records"
)
parser.add_argument("--root", type=Path, required=True)
root = parser.parse_args().root.resolve()
tools = root / "re/tooling/sw2026"
src = root / "src"
sys.path[:0] = [str(src), str(root / "tests/Convert/Solidworks/PlainWriting")]
from MakePlainDoc import MakePlainDoc

temporary = TemporaryDirectory(prefix="WriterPackingEvidenceSmoke-")
case = Path(temporary.name)
print(case, flush=True)
env = {**os.environ, "PYTHONPATH": str(src)}
guard = """
import runpy, sys

def offline(event, args):
    if event in {"subprocess.Popen", "os.system", "os.exec", "os.startfile"} or event.startswith("socket."):
        raise RuntimeError(f"offline command tried {event}")
    if event == "import" and args[0].startswith(("pythoncom", "win32com")):
        raise RuntimeError(f"offline command tried COM import {args[0]}")

sys.addaudithook(offline)
sys.argv = sys.argv[1:]
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0].rsplit("\\\\", 1)[0])
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def write(path, value):
    data = (
        value
        if type(value) is bytes
        else (json.dumps(value, allow_nan=False) + "\n").encode()
    )
    path.write_bytes(data)
    return {"path": path.name, "sha256": sha256(data).hexdigest(), "bytes": len(data)}


def gethash(path):
    return sha256(path.read_bytes()).hexdigest()


read_only_guard = """
import os, sys

def refuse_writes(event, args):
    mutations = {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "os.link", "os.symlink", "os.chmod", "os.truncate"}
    if event in mutations or event == "open" and args[2] & (
        os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
    ):
        raise RuntimeError(f"read-only command tried {event}")

sys.addaudithook(refuse_writes)
"""


def run(program, *args, failure=None, read_only=False):
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            read_only_guard + guard if read_only else guard,
            (tools / program).as_posix(),
            *map(str, args),
        ],
        env=env,
        text=True,
        capture_output=True,
        timeout=160,
    )
    if failure:
        assert result.returncode == 1 and failure in result.stderr, (
            result.returncode,
            result.stdout,
            result.stderr,
        )
        print("held:", result.stderr.strip().split(": held: ")[-1], flush=True)
    else:
        assert result.returncode == 0, (result.returncode, result.stdout, result.stderr)
        return json.loads(result.stdout)


def option(path, sha=None):
    return str(path), sha or gethash(path)


bundle = case / "Bundle"
phases = case / "Phases"


expect = case / "Expectations.json"
locator = case / "Unpublished" / "Smoke.SLDPRT"

control = case / "Control.SLDPRT"
edit_control = case / "EditControl.SLDPRT"

control_pin = {
    "native_locator": str(control),
    "sha256": write(control, b"synthetic control marker")["sha256"],
}
edit_pin = {
    "native_locator": str(edit_control),
    "sha256": write(edit_control, b"synthetic edited control marker")["sha256"],
}
expected = {
    "control": control_pin,
    "edited_control": edit_pin,
    "initial_depth_mm": 4,
    "edit": {"dimension": "depth", "value_mm": 8},
}
expect_pin = write(expect, expected)
points_mm = ((0, 0), (10, 0), (10, 20), (0, 20))
document = MakePlainDoc("Smoke", points_mm, 4)
neutral = case / "Neutral.json"
write(neutral, document.to_dict())
exe = case / "NeverRun.exe"
exe.write_bytes(b"synthetic non-executable")
exe_sha = gethash(exe)


def offline_stage(program, *args):
    print(program, flush=True)
    resp = subprocess.run(
        [sys.executable, "-B", str(tools / program), *map(str, args)],
        env=env,
        capture_output=True,
        text=True,
        timeout=140,
    )
    if resp.returncode:
        raise RuntimeError(resp.stderr[-1200:])
    return json.loads(resp.stdout)


offline_stage(
    "PrepareWriterMeasurementRequest.py",
    "--neutral",
    neutral,
    "--expectations",
    expect,
    "--native-locator",
    locator,
    "--written-at",
    "1767225600",
    "--output",
    bundle,
)
run(
    "PrepareWriterPhaseInputs.py",
    "--bundle",
    bundle,
    "--request-sha256",
    gethash(bundle / "MeasurementRequest.json"),
    "--expectations",
    expect,
    "--expectations-sha256",
    gethash(expect),
    "--executable",
    exe,
    "--executable-sha256",
    exe_sha,
    "--output",
    phases,
)
phase_file = phases / "PhaseInputs.json"
candidate_pin = json.loads(phase_file.read_bytes())["candidate"]
candidate = Path(candidate_pin["path"])
observations = {}
sources = (
    ("ControlBefore", control, control_pin["sha256"], None),
    ("EditControl", edit_control, edit_pin["sha256"], None),
    ("CandidateGenerated", candidate, candidate_pin["sha256"], 0.008),
    ("ControlAfter", control, control_pin["sha256"], None),
)


def state(depth):
    names = (
        "Front Plane",
        "Top Plane",
        "Right Plane",
        "Origin",
        "Sketch1",
        "Boss-Extrude1",
        "Material <not specified>",
    )
    types = (
        "RefPlane",
        "RefPlane",
        "RefPlane",
        "OriginProfileFeature",
        "ProfileFeature",
        "Extrusion",
        "MaterialFolder",
    )
    points = [(x / 1000, y / 1000, 0) for x, y in points_mm]
    return {
        "bodies": 1,
        "dimension_driving": True,
        "depth_m": depth,
        "volume_m3": 0.0002 * depth,
        "area_m2": 0.0004 + 0.06 * depth,
        "centre_of_mass_m": [0.005, 0.010, depth / 2],
        "mass_kg": 0.0002 * depth,
        "document_density_kg_m3": 1,
        "effective_density_kg_m3": 1,
        "faces": 6,
        "edges": 12,
        "vertices": 8,
        "sketch_relations": 0,
        "tree": [
            {
                "name": name,
                "type": kind,
                "suppressed": False,
                "status": 0,
                "warning": False,
            }
            for name, kind in zip(names, types, strict=True)
        ],
        "sketch_segments": [
            {"kind": 0, "points": [left, right]}
            for left, right in zip(points, points[1:] + points[:1], strict=True)
        ],
    }


def observe(role, source_sha, order, depth):
    lifetime = {"pid": 300 + order, "started": f"windows:{order * 100}"}
    return {
        "role": role,
        "passed": True,
        "source_sha256": source_sha,
        "open_errors": 0,
        "open_warnings": 0,
        "oracle_identity": {
            **lifetime,
            "sha256": exe_sha,
            "build": "synthetic",
            "revision": "synthetic",
        },
        "exit": {
            **lifetime,
            "observation": "windows_process_exit_handle",
            "exit_code": 0,
            "exit_filetime": order * 100 + 50,
        },
        "states": {"Initial": state(depth), "Rebuilt": state(depth)},
    }


for index, (role, source, pin, edit) in enumerate(sources, 1):
    folder = case / role
    folder.mkdir()
    record = observe(role, pin, index, 0.008 if role == "EditControl" else 0.004)
    if role == "CandidateGenerated":
        derivative = folder / "Edited.SLDPRT"
        derivative_sha = write(derivative, b"synthetic derivative marker")["sha256"]
        record["states"]["Edited"] = state(0.008)
        record["save_status"] = {"saved": True, "errors": 0, "warnings": 0}
        record["derivative_sha256"] = derivative_sha
    observations[role] = folder / "Record.json"
    write(observations[role], record)


def prepare(folder):
    return run(
        "PrepareWriterReopenInput.py",
        "--phase-inputs",
        phases,
        "--phase-inputs-sha256",
        gethash(phase_file),
        "--control-before",
        *option(observations["ControlBefore"]),
        "--edit-control",
        *option(observations["EditControl"]),
        "--candidate-generated",
        *option(observations["CandidateGenerated"]),
        "--control-after",
        *option(observations["ControlAfter"]),
        "--output",
        folder,
    )


reopen = case / "ReopenInput"
prepared = prepare(reopen)
baseline = observe("CandidateReopen", derivative_sha, 5, 0.008)
observation = case / "CandidateReopen" / "Record.json"
observation.parent.mkdir()
write(observation, baseline)


final = case / "FinalControl" / "Record.json"
final.parent.mkdir()
write(final, observe("ControlAfter", control_pin["sha256"], 6, 0.004))


def stamp(n):
    return (
        datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=n)
    ).isoformat()


for j, (role, obs) in enumerate(
    {**observations, "CandidateReopen": observation, "FinalControl": final}.items(), 1
):
    label = "ControlAfter" if role == "FinalControl" else role
    req = (reopen if role == "CandidateReopen" else phases) / (label + ".json")
    folder = obs.parent
    (folder / "Request.json").write_bytes(req.read_bytes())
    (folder / "Worker.log").write_bytes(b"synthetic process fixture")
    write(
        folder / "Custody.json",
        dict(
            schema="kit.sw2026.encoder-worker-custody.v1",
            role=label,
            worker_pid=900 + j,
            worker_started_utc=stamp(j * 10 - 1),
            worker_ended_utc=stamp(j * 10 + 6),
            worker_exit_code=0,
            timed_out=False,
            request_sha256=gethash(req),
            record_sha256=gethash(obs),
            worker_log_sha256=gethash(folder / "Worker.log"),
        ),
    )

sys.path.insert(0, str(tools))
from RunWriterSequence import run_sequence
fixture_paths = {**observations, "CandidateReopen": observation, "FinalControl": final}
seen = []
def adapter(role, request, output):
    seen.append(role)
    target = output
    start = datetime.now(timezone.utc)
    code = "import shutil,sys;shutil.copytree(sys.argv[1],sys.argv[2], dirs_exist_ok=True)"
    subprocess.run([sys.executable, "-B", "-c", code, str(fixture_paths[role].parent), str(target)], check=True)
    write(target / "Request.json", request)
    custody = json.loads((target / "Custody.json").read_bytes())
    from VerifyWriterWorkerCustody import timestamp
    end = datetime.now(timezone.utc)
    custody.update(worker_started_utc=start.isoformat(), worker_ended_utc=end.isoformat())
    payload = json.loads((target / "Record.json").read_bytes())
    payload["exit"]["started"] = payload["oracle_identity"]["started"] = f"windows:{timestamp(start.isoformat())}"
    payload["exit"]["exit_filetime"] = timestamp(end.isoformat())
    custody["record_sha256"] = write(target / "Record.json", payload)["sha256"]
    custody["request_sha256"] = gethash(target / "Request.json")
    write(target / "Custody.json", custody)
    record = target / "Record.json"
    return record, gethash(record)
result = run_sequence(phases, gethash(phase_file), case / "Runner", adapter)
assert seen == list(order_expected := ("ControlBefore", "EditControl", "CandidateGenerated", "ControlAfter", "CandidateReopen", "FinalControl"))
assert result["write_verification"] == "pending" and result["capture_authorized"] is False
assert len(result["history"]) == 8 and result["history"][-1] == result["decision"]
assert all(gethash(Path(pin["path"])) == pin["sha256"] for pin in result["history"])
assert [row[0] for row in result["observations"]] == list(order_expected)
assert gethash(Path(result["reopen_input"]) / "ReopenInput.json") == result["reopen_sha256"]
decisions = result["history"]
intermediate = [arg for step in decisions[1:-1] for arg in ("--sequence-predecessor", step["path"])]
runner_observations = {role: (path, sha) for role, path, sha in result["observations"]}
run(
    "PrepareWriterOwnerHandoff.py",
    "--reopen-input", result["reopen_input"], "--reopen-input-sha256", result["reopen_sha256"],
    "--candidate-reopen", *runner_observations["CandidateReopen"],
    "--final-control", *runner_observations["FinalControl"],
    "--expectations", expect, "--expectations-sha256", expect_pin["sha256"],
    "--sequence-root-decision", decisions[0]["path"], "--sequence-root-sha256", decisions[0]["sha256"],
    "--sequence-decision", decisions[-1]["path"], "--sequence-sha256", decisions[-1]["sha256"],
    *intermediate, "--output", case / "RunnerOwner",
)
owner_file = case / "RunnerOwner/OwnerHandoff.json"
owner_args = ["--handoff", owner_file, "--handoff-sha256", gethash(owner_file)]
offline_stage("VerifyWriterRebuilds.py", *owner_args, *intermediate, "--output", case / "RunnerBuild")
build_file = case / "RunnerBuild/RebuildEvidence.json"
offline_stage(
    "PrepareWriterPackingEvidence.py", *owner_args, *intermediate, "--rebuild", build_file,
    "--rebuild-sha256", gethash(build_file), "--output", case / "RunnerPack",
)
runner_pack = case / "RunnerPack/PackingEvidence.json"
packed = json.loads(runner_pack.read_bytes())
assert packed["stage"] == "packing_held" and packed["write_verification"] == {"status": "pending"}
assert packed["sequence_root_decision"] == decisions[0] and packed["sequence_decision"] == decisions[-1]
print("runner anchors preserved through owner handoff, rebuilds and packing hold", flush=True)


def preflight(path, *args, pin=None, failure=None):
    return run(
        "CheckWriterAttestationPrerequisites.py",
        "--packing", path, "--packing-sha256", pin or gethash(path), *args,
        failure=failure, read_only=True,
    )


decision_digests = ("--sequence-root-sha256", decisions[0]["sha256"], "--sequence-sha256", decisions[-1]["sha256"])
report = preflight(runner_pack, *decision_digests, *intermediate)
assert report["stage"] == "packing_held" and report["write_verification"] == {"status": "pending"}
assert report["capture_authorized"] is False
assert report["packing_holds"] == packed["holds"]
assert report["offline_checks"]["phase_order"] == list(order_expected)
assert report["offline_checks"]["total_numeric_checks"] == packed["numeric_checks"]
assert report["offline_checks"]["retained_builds"] == ["BuildA", "BuildB"]
assert report["offline_checks"]["decision_anchors_replayed"] is True
assert report["offline_checks"]["independent_decision_digests_matched"] is True
assert {row["code"] for row in report["outstanding"]} == {
    "known_oracle_identity_missing", "independent_native_capture_missing",
    "six_phase_attestation_route_missing", "owner_attestation_review_pending",
}
missing = preflight(runner_pack)
assert {row["code"] for row in missing["outstanding"]} - {row["code"] for row in report["outstanding"]} == {
    "independent_decision_digests_missing", "decision_predecessors_missing",
}
assert missing["offline_checks"]["decision_anchors_replayed"] is False
packing_bound = preflight(runner_pack, *intermediate)
assert packing_bound["offline_checks"]["decision_anchors_replayed"] is True
assert packing_bound["offline_checks"]["independent_decision_digests_matched"] is False
preflight(runner_pack, *decision_digests, *intermediate, pin="0" * 64, failure="packing evidence")
preflight(runner_pack, *decision_digests, *intermediate[2:], failure="sequence predecessor pin")
preflight(runner_pack, "--sequence-root-sha256", decisions[-1]["sha256"],
          "--sequence-sha256", decisions[0]["sha256"], *intermediate, failure="independent decision digests")
preflight(runner_pack, *decision_digests, *intermediate[2:4], *intermediate[:2], *intermediate[4:],
          failure="sequence predecessor pin")

tampered_dir = case / "TamperedPack"
tampered_dir.mkdir()
tampered_pack = tampered_dir / "PackingEvidence.json"
write(tampered_pack, {**packed, "holds": [*packed["holds"], "additional owner hold"]})
assert preflight(tampered_pack)["packing_holds"] == [*packed["holds"], "additional owner hold"]
write(tampered_pack, {**packed, "numeric_checks": packed["numeric_checks"] + 1})
preflight(tampered_pack, *decision_digests, *intermediate, failure="packing numeric check total")
write(tampered_pack, {**packed, "phase_order": list(reversed(packed["phase_order"]))})
preflight(tampered_pack, failure="packing phase order")
tampered_rows = {**packed["phases"], "FinalControl": {
    **packed["phases"]["FinalControl"], "observer_role": "FinalControl",
}}
write(tampered_pack, {**packed, "phases": tampered_rows})
preflight(tampered_pack, *decision_digests, *intermediate, failure="FinalControl packing row")

for retained, detail in (
    (Path(runner_observations["FinalControl"][0]).with_name("Worker.log"), "worker custody files"),
    (build_file.parent / "BuildB" / "Candidate.json", "BuildB/Candidate.json"),
):
    original = retained.read_bytes()
    try:
        retained.write_bytes(original + b"\n")
        preflight(runner_pack, *decision_digests, *intermediate, failure=detail)
    finally:
        retained.write_bytes(original)
print(f"preflight replayed six roles and {packed['numeric_checks']} checks; synthetic evidence held", flush=True)
try:
    run_sequence(phases, gethash(phase_file), case / "Runner", adapter)
    raise AssertionError("reused history accepted")
except FileExistsError:
    pass

bad_seen = []
def missing_custody(role, request, output):
    bad_seen.append(role)
    record, pin = adapter(role, request, output)
    (record.parent / "Custody.json").unlink()
    return record, pin
try:
    run_sequence(phases, gethash(phase_file), case / "MissingCustody", missing_custody)
    raise AssertionError("missing custody accepted")
except (OSError, ValueError):
    pass
assert bad_seen == ["ControlBefore"]
def interrupt(role, request, output):
    raise InterruptedError("synthetic phase interruption")
try:
    run_sequence(phases, gethash(phase_file), case / "Interrupted", interrupt)
except InterruptedError:
    pass
else:
    raise AssertionError("interruption ignored")
try:
    run_sequence(phases, gethash(phase_file), case / "Interrupted", adapter)
except FileExistsError:
    pass
else:
    raise AssertionError("interrupted directory reused")

def stale(role, request, target):
    import shutil
    shutil.copytree(fixture_paths[role].parent, target, dirs_exist_ok=True)
    return target / "Record.json", gethash(target / "Record.json")
try:
    run_sequence(phases, gethash(phase_file), case / "Stale", stale)
except ValueError as error:
    assert "outside current phase" in str(error), error
else:
    raise AssertionError("stale worker accepted")
print("runner synthetic subprocess order, stale custody and interrupted history refusal passed", flush=True)

selector = tools / "SelectWriterPhase.py"
order = (
    "ControlBefore",
    "EditControl",
    "CandidateGenerated",
    "ControlAfter",
    "CandidateReopen",
    "FinalControl",
)
paths = {**observations, "CandidateReopen": observation, "FinalControl": final}


def select(n, extra=(), bad=False, proof=()):
    cmd = [
        sys.executable,
        "-B",
        "-c",
        guard,
        selector.as_posix(),
        "--phase-inputs",
        str(phases),
        "--phase-sha256",
        gethash(phase_file),
    ]
    for role in order[:n]:
        cmd += ["--record", role, str(paths[role]), gethash(paths[role])]
    if n >= 4 and not extra:
        cmd += ["--reopen-input", str(reopen), "--reopen-sha256", prepared["sha256"]]
    cmd += list(extra) + list(proof)
    result = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=160)
    if bad:
        assert result.returncode == 1, (result.stdout, result.stderr)
        print("held:", result.stderr.strip(), flush=True)
        return
    assert result.returncode == 0, (result.stdout, result.stderr)
    data = json.loads(result.stdout)
    assert (
        data["write_verification"] == "pending" and data["capture_authorized"] is False
    )
    assert data["next_phase"] == (order[n] if n < 6 else None)
    print(n, data["status"], data["next_phase"], flush=True)
    return data.get("sequence_decision")


prior = []
history = []
for n in range(7):
    out = case / f"Decision{n}"
    proof = select(n, proof=[*prior, "--sequence-output", str(out)])
    assert proof["sha256"] == gethash(out / "Decision.json")
    prior = ["--prior-decision", proof["path"], "--prior-sha256", proof["sha256"]]
    history.append(prior)
select(2, bad=True, proof=[*history[0], "--sequence-output", str(case / "Skipped")])
assert not (case / "Skipped").exists()
select(6)
select(
    0,
    [
        "--record",
        "EditControl",
        str(paths["EditControl"]),
        gethash(paths["EditControl"]),
    ],
    bad=True,
)
cmd = [
    sys.executable,
    "-B",
    "-c",
    guard,
    selector.as_posix(),
    "--phase-inputs",
    str(phases),
    "--phase-sha256",
    gethash(phase_file),
]
for role in order[:4]:
    cmd += ["--record", role, str(paths[role]), gethash(paths[role])]
result = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=160)
assert (
    result.returncode == 0
    and json.loads(result.stdout)["status"] == "prepare_reopen_input"
), (result.stdout, result.stderr)
print("held for reopen input", flush=True)
old_control = control.read_bytes()
control.write_bytes(b"stale control")
select(0, bad=True)
control.write_bytes(old_control)
original_request = (phases / "EditControl.json").read_bytes()
(phases / "EditControl.json").write_bytes(b"{}")
select(0, bad=True)
(phases / "EditControl.json").write_bytes(original_request)
log = paths["ControlBefore"].parent / "Worker.log"
original_log = log.read_bytes()
log.write_bytes(b"tampered")
select(1, bad=True)
custody_file = log.parent / "Custody.json"
original_custody = custody_file.read_bytes()
replacement = json.loads(original_custody)
replacement["worker_log_sha256"] = gethash(log)
write(custody_file, replacement)
select(1)
select(2, bad=True, proof=[*history[1], "--sequence-output", str(case / "Substitution")])
assert not (case / "Substitution").exists()
custody_file.write_bytes(original_custody)
log.write_bytes(original_log)
handoff_args = (
    "PrepareWriterOwnerHandoff.py",
    "--reopen-input",
    reopen,
    "--reopen-input-sha256",
    prepared["sha256"],
    "--candidate-reopen",
    *option(observation),
    "--expectations",
    expect,
    "--expectations-sha256",
    expect_pin["sha256"],
    "--final-control",
    *option(final),
)
anchors = [
    "--sequence-root-decision", history[0][1], "--sequence-root-sha256", history[0][3],
    "--sequence-decision", history[-1][1], "--sequence-sha256", history[-1][3],
]
for step in history[1:-1]:
    anchors.extend(("--sequence-predecessor", step[1]))
run(*handoff_args, "--output", case / "Pinned", *anchors)
pinned = json.loads((case / "Pinned/OwnerHandoff.json").read_bytes())
assert pinned["sequence_root_decision"]["sha256"] == history[0][3]
assert pinned["sequence_decision"]["sha256"] == history[-1][3]
assert pinned["write_verification"] == {"status": "pending"}
anchors[-1], anchors[-3] = anchors[-3], anchors[-1]
run(*handoff_args, "--output", case / "Reordered", *anchors, failure="sequence predecessor pin")
assert not (case / "Reordered").exists()
run(*handoff_args, "--output", case / "Final")
h = case / "Final/OwnerHandoff.json"
offline_stage(
    "VerifyWriterRebuilds.py",
    "--handoff",
    h,
    "--handoff-sha256",
    gethash(h),
    "--output",
    case / "Rebuild",
)
r = case / "Rebuild/RebuildEvidence.json"
offline_stage(
    "PrepareWriterPackingEvidence.py",
    "--handoff",
    h,
    "--handoff-sha256",
    gethash(h),
    "--rebuild",
    r,
    "--rebuild-sha256",
    gethash(r),
    "--output",
    case / "Packed",
)
packing = json.loads((case / "Packed/PackingEvidence.json").read_bytes())
assert packing["phase_order"] == [role for role, *_ in sources] + [
    "CandidateReopen",
    "FinalControl",
]
assert packing["phases"]["FinalControl"]["observer_role"] == "ControlAfter"
assert packing["write_verification"] == {"status": "pending"}
assert packing["numeric_checks"] == sum(
    sum(row["numeric_checks"].values()) for row in packing["phases"].values()
)
assert packing["stage"] == "packing_held", packing
unanchored = preflight(case / "Packed/PackingEvidence.json")
assert unanchored["offline_checks"]["decision_anchors_replayed"] is False
assert "decision_anchors_missing" in {row["code"] for row in unanchored["outstanding"]}
assert not list(case.rglob("Measurement.json")), "unexpected Measurement.json"
print("packing_held; no Measurement.json", flush=True)
temporary.cleanup()
