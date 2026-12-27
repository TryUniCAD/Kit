# SPDX-License-Identifier: MIT
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


# Write exact synthetic JSON bytes and return their inventory pin.
def write(path, value):
    raw = json.dumps(value, sort_keys=True).encode("utf-8")
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


# Build one full synthetic layout with unreadable-as-JSON evidence sentinels.
def fixture(root):
    dirs = {}
    for key in ("guard", "runner", "capture", "reader", "other-reader", "worker", "field-output",
                "worker-output", "challenged", "experiments", "controls", "inputs", "supplemental",
                "receipts", "evidence", "prior-run"):
        dirs[key] = root / key
        dirs[key].mkdir()
    run = dirs["prior-run"]
    (run / "Store" / "objects").mkdir(parents=True)
    (run / "NativeCheckpoints").mkdir()
    nested = dirs["worker-output"] / "nested"
    nested.mkdir()
    sentinel = b"synthetic sentinel: if parsed, the process must fail"
    names = (dirs["evidence"] / "Exposure.sqlite3", dirs["guard"] / "Status.json", run / "AuthoringPlan.json",
             run / "CatalogueResult.json", run / "Store" / "ledger.sqlite3", dirs["guard"] / "Progress.json",
             dirs["receipts"] / "Enabled.json", dirs["receipts"] / "synthetic.learned.json")
    files = {}
    for path in names:
        path.write_bytes(sentinel)
        files[str(path)] = sha256(sentinel).hexdigest()
    for path in (dirs["inputs"] / "case.sldprt", dirs["worker-output"] / "Report.json",
                 run / "NativeCheckpoints" / "unlisted.json"):
        path.write_bytes(sentinel)
    runner_rev, reader_rev, worker_rev, capture_rev = (key * 40 for key in "1234")
    cfg = dirs["guard"] / "Worker.json"
    worker = dict(output=str(dirs["worker-output"]), reader=str(dirs["reader"]),
                  pins=dict(reader=reader_rev, runner=worker_rev), prior_challenges=str(dirs["challenged"]),
                  experiments=str(dirs["experiments"]), controls=[str(dirs["controls"])],
                  inputs={"synthetic": str(dirs["inputs"] / "case.sldprt")})
    files[str(cfg)] = write(cfg, worker)
    spec = dict(config=cfg.name, config_sha256=files[str(cfg)], root=str(dirs["worker"]), revision=worker_rev,
                receipts=str(dirs["receipts"]), progress=str(dirs["guard"] / "Progress.json"))
    field = dirs["guard"] / "FieldCycle.json"
    files[str(field)] = write(field, dict(output=str(dirs["field-output"]), reader=str(dirs["reader"]),
                                        pins=dict(reader=reader_rev)))
    supervisor = dirs["guard"] / "Supervisor.json"
    settings = dict(revision=runner_rev, snapshot=files[str(names[1])], workers=dict(learning=spec))
    files[str(supervisor)] = write(supervisor, settings)
    selection = root / "Selection.json"
    selected = dict(supervisor=str(supervisor), runner=str(dirs["runner"]),
                    exposure_roots=dict(learning=[str(dirs["supplemental"])]))
    files[str(selection)] = write(selection, selected)
    evidence = dirs["evidence"]
    inventory = dict(version=1, producer_revision="5f23e121926e6915d2e0801024ef7b7d2a641dc5",
                     provenance="synthetic fixture", training_only=True, recovery_inventory_sha256="9" * 64,
                     scope=dict(status_sha256=files[str(names[1])], registered_workers=["learning"],
                                receipt_files=dict(learning=[str(path) for path in names[-2:]]),
                                cohorts={str(run): dict(authoring_plan_sha256=files[str(names[2])], replay_sources=True)},
                                capture_checkouts={str(dirs["capture"]): capture_rev}),
                     files=files, directories=list(map(str, (evidence, run, run / "Store", run / "Store" / "objects",
                                                              run / "NativeCheckpoints", dirs["receipts"]))),
                     checkouts={str(dirs[key]): rev for key, rev in (("runner", runner_rev), ("reader", reader_rev),
                                 ("worker", worker_rev), ("capture", capture_rev), ("other-reader", reader_rev))},
                     report_roots=dict(learning=[str(dirs[key]) for key in ("field-output", "worker-output", "challenged",
                                                                          "experiments", "controls", "inputs", "supplemental")]))
    return dirs, inventory, selection, selected, supervisor, settings, cfg, worker, field, nested


# Audit the real CLI subprocess and allow only the exact configuration and inventory reads.
def invoke(root, script, inventory, selection, evidence, allow, want, reason=None, override=None, raw=None):
    inv_path = root / "Inventory.json"
    if raw is None:
        digest = write(inv_path, inventory)
    else:
        inv_path.write_bytes(raw)
        digest = sha256(raw).hexdigest()
    argv = [str(script), "--inventory", str(inv_path), "--inventory-sha256", override or digest,
            "--selection", str(selection), "--evidence-dir", str(evidence)]
    harness = """
from argparse import ArgumentParser
from hashlib import sha256
import ctypes
import json, locale, os, re, stat, sys
os.environ["LANGUAGE"] = "C"
from pathlib import Path
ArgumentParser().add_argument("--warmup")
entry = Path(sys.argv[1])
program = compile(entry.read_bytes(), str(entry), 'exec')
allowed = {Path(p) for p in json.loads(sys.argv[2])}
sys.argv = sys.argv[3:]
def audit(event, args):
    if event == 'open' and (not isinstance(args[0], str) or Path(args[0]) not in allowed or args[1] != 'r'):
        raise AssertionError('unexpected open: ' + repr(args))
    if event in {'os.listdir', 'os.scandir', 'os.walk', 'subprocess.Popen', 'sqlite3.connect', 'socket.connect'}:
        raise AssertionError('unexpected operation: ' + event)
sys.addaudithook(audit)
exec(program, {'__name__': '__main__'})
"""
    permitted = json.dumps([str(inv_path), *map(str, allow)])
    result = subprocess.run([sys.executable, "-I", "-B", "-c", harness, str(script), permitted, *argv],
                            capture_output=True, text=True, timeout=10)
    if result.returncode != want or (reason and reason not in result.stdout):
        raise AssertionError(f"expected {want} and {reason}; got {result.returncode}\n{result.stdout}{result.stderr}")
    return json.loads(result.stdout)


# Run real CLI cases, restoring fixture changes before subsequent scenarios.
def main():
    script = Path(__file__).with_name("TrainingScopePrecheck.py").resolve()
    with TemporaryDirectory(prefix="TrainingScope-") as temp:
        root = Path(temp)
        dirs, inventory, selection, selected, supervisor, settings, cfg, worker, field, nested = fixture(root)
        allowed = [selection, supervisor, cfg, field]
        evidence = dirs["evidence"]
        good = invoke(root, script, inventory, selection, evidence, allowed, 0)
        if good["status"] != "locations_matched" or good["report_root_count"] != 7 or good["custodian_cohort_count"] != 1:
            raise AssertionError(good)
        inv_path = root / "Inventory.json"
        direct = subprocess.run([sys.executable, "-I", "-B", str(script), "--inventory", str(inv_path),
                                 "--inventory-sha256", sha256(inv_path.read_bytes()).hexdigest(),
                                 "--selection", str(selection), "--evidence-dir", str(evidence)],
                                capture_output=True, text=True, timeout=10, check=True)
        if json.loads(direct.stdout) != good:
            raise AssertionError(direct.stdout)
        print("PASS direct CLI and complete fixture with case opens, enumeration and process dispatch forbidden")
        empty = deepcopy(inventory)
        empty["scope"]["cohorts"] = {}
        invoke(root, script, empty, selection, evidence, allowed, 3, "empty training cohort")
        collision = deepcopy(inventory)
        owner, wrapper = deepcopy(settings), deepcopy(selected)
        spec = owner["workers"].pop("learning")
        spec["parent"] = spec["progress"]
        owner["workers"]["collision"] = spec
        wrapper["exposure_roots"]["collision"] = wrapper["exposure_roots"].pop("learning")
        collision["scope"]["registered_workers"] = ["collision"]
        for roster in (collision["scope"]["receipt_files"], collision["report_roots"]):
            roster["collision"] = roster.pop("learning")
        collision["files"][str(supervisor)] = write(supervisor, owner)
        collision["files"][str(selection)] = write(selection, wrapper)
        invoke(root, script, collision, selection, evidence, allowed, 3, "collision challenge request")
        request = dirs["guard"] / "Challenges" / "synthetic" / "ProgressCaptureRequest.json"
        request.parent.mkdir(parents=True)
        collision["files"][str(request)] = write(request, {"synthetic": True})
        invoke(root, script, collision, selection, evidence, allowed, 0)
        write(supervisor, settings)
        write(selection, selected)
        print("PASS empty training scope and collision challenge request coverage")
        for path in inventory["report_roots"]["learning"]:
            changed = deepcopy(inventory)
            changed["report_roots"]["learning"].remove(path)
            invoke(root, script, changed, selection, evidence, allowed, 3, "report roots differ")
        print("PASS all seven required report roots individually omitted")
        for reason, change in (
            ("duplicate learning custody report roots", lambda i: i["report_roots"]["learning"].append(str(dirs["inputs"]))),
            ("report roots differ", lambda i: i["report_roots"]["learning"].append(str(dirs["other-reader"]))),
            ("exactly the registered workers", lambda i: i["report_roots"].update(precision=[])),
            ("missing learning enabled rule roster", lambda i: i["scope"]["receipt_files"]["learning"].pop(0)),
            ("another supervisor snapshot", lambda i: i["scope"].update(status_sha256="0" * 64)),
            ("conflicting custody pin for learning configuration", lambda i: i["files"].update({str(cfg): "0" * 64})),
            ("missing custody entry for controller ledger", lambda i: i["files"].pop(str(dirs["prior-run"] / "Store/ledger.sqlite3"))),
            ("missing capture checkout in custody scope", lambda i: i["scope"]["capture_checkouts"].clear()),
        ):
            changed = deepcopy(inventory)
            change(changed)
            invoke(root, script, changed, selection, evidence, allowed, 3, reason)
        print("PASS duplicate, extra, wrong worker, missing receipt, wrong snapshot, and conflicting or missing pins")
        invoke(root, script, inventory, selection, evidence, allowed, 3, "inventory SHA-256 differs", "0" * 64)
        cfg.write_bytes(b"{}")
        invoke(root, script, inventory, selection, evidence, allowed, 3, "learning configuration SHA-256 differs")
        write(cfg, worker)
        db = evidence / "Exposure.sqlite3"
        moved = evidence / "Moved.sqlite3"
        db.rename(moved)
        invoke(root, script, inventory, selection, evidence, allowed, 3, "missing persistent exposure store location")
        moved.rename(db)
        invoke(root, script, inventory, selection, evidence, allowed, 3, "duplicate JSON key",
               raw=b'{"version":1,"version":1}')
        alias = cfg.with_name("WorkerHardLink.json")
        os.link(cfg, alias)
        invoke(root, script, inventory, selection, evidence, allowed, 3, "regular file without links")
        alias.unlink()
        print("PASS mismatched inventory bytes, duplicate keys, modified config, hard links and absent store")
        changed = deepcopy(inventory)
        selected["exposure_roots"]["learning"].append(str(nested))
        changed["files"][str(selection)] = write(selection, selected)
        changed["report_roots"]["learning"].append(str(nested))
        invoke(root, script, changed, selection, evidence, allowed, 3, "nested report root")
        selected["exposure_roots"]["learning"].pop()
        write(selection, selected)
        dirs["supplemental"].rename(root / "MovedSupplemental")
        invoke(root, script, inventory, selection, evidence, allowed, 3, "missing report root location")
        (root / "MovedSupplemental").rename(dirs["supplemental"])
        stop = dirs["guard"] / "Stop.json"
        stop.touch()
        invoke(root, script, inventory, selection, evidence, allowed, 3, "owner stop marker present")
        stop.unlink()
        print("PASS nested report roots, missing physical report root and owner stop marker")
        changed = deepcopy(inventory)
        saved_field = field.read_bytes()
        different = json.loads(saved_field)
        different["reader"] = str(dirs["other-reader"])
        changed["files"][str(field)] = write(field, different)
        invoke(root, script, changed, selection, evidence, allowed, 3, "share one reader checkout")
        field.write_bytes(saved_field)
        print("PASS separate field SDK with the same revision")
        changed = deepcopy(inventory)
        other_cfg = dirs["guard"] / "SecondWorker.json"
        other_worker = dict(worker, reader=str(dirs["other-reader"]))
        changed["files"][str(other_cfg)] = write(other_cfg, other_worker)
        settings["workers"]["precision"] = dict(settings["workers"]["learning"], config=other_cfg.name,
                                                config_sha256=changed["files"][str(other_cfg)])
        changed["files"][str(supervisor)] = write(supervisor, settings)
        changed["scope"]["registered_workers"].append("precision")
        changed["scope"]["receipt_files"]["precision"] = changed["scope"]["receipt_files"]["learning"]
        changed["report_roots"]["precision"] = changed["report_roots"]["learning"]
        selected["exposure_roots"]["precision"] = selected["exposure_roots"]["learning"]
        changed["files"][str(selection)] = write(selection, selected)
        invoke(root, script, changed, selection, evidence, [*allowed, other_cfg], 3, "share one reader checkout")
        print("PASS split SDK location across registered workers")


if __name__ == "__main__":
    main()
