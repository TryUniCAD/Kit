# SPDX-License-Identifier: MIT
"""Exercise deployment, rollback and recovery with real supervisor processes and synthetic work."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
from CheckGapPairedRecovery import INSPECTOR, canonical, digest, exposure_fixture, extract, file_digest, put, require
from Records import digest as record_digest

SCOPE = "synthetic_offline_rehearsal"
MAX_CALLS = 10
WORKER = '''import hashlib, json, os, sys
from pathlib import Path
import time
job = os.environ["GAP_JOB"]
with open(os.path.join(sys.argv[1], "Executions.txt"), "a", encoding="utf-8") as log:
    log.write(job + "\\n")
time.sleep(float(sys.argv[2]))
evidence = Path(os.environ["GAP_RESULT"]).with_name("evidence.txt")
evidence.write_text("synthetic evidence for " + job, encoding="utf-8")
Path(os.environ["GAP_RESULT"]).write_text(json.dumps(dict(job=job, outcome="completed", reason="synthetic evidence recorded",
    evidence=[dict(path=str(evidence), sha256=hashlib.sha256(evidence.read_bytes()).hexdigest())])), encoding="utf-8")
'''


def end_tree(pid):
    # The exit code is no evidence: a launcher that ends with its child makes taskkill report an error. Callers check the locks.
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)


class Scenario:
    def __init__(self, root, name, packs, revisions, repo):
        self.root, self.name, self.repo = root, name, repo
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GAP_", "PYTHON"))} | {"USERPROFILE": str(root)}
        self.workspace = root / "KitRecoveryRehearsals" / ("smoke-" + name)
        self.installation = self.workspace / "Installation"
        self.guard, self.store = self.installation / "Guard", self.installation / "Store"
        self.revisions, self.calls, self.roster = revisions[:2], [], {}
        self.reader = dict(root=str(self.workspace / "Checkouts" / revisions[2]), revision=revisions[2])
        for folder in (self.guard, self.store, self.installation / "Output", self.workspace / "History", self.workspace / "Scratch",
                       self.workspace / "Registry", self.workspace / "Parts"):
            folder.mkdir(parents=True)
        shutil.copytree(packs, self.workspace / "SourceBackups", copy_function=os.link)
        self.inspector = extract(repo, root / "inspector-source", INSPECTOR, [
            "InspectExposureBackup.py", "BackupExposure.py", "ExposureSchema.py", "TrainingInventory.py"])
        shutil.copytree(self.inspector, self.workspace / "inspector")
        (self.workspace / "Parts" / "Synthetic.SLDPRT").write_bytes(b"synthetic part bytes, never decoded")
        self.worker = self.workspace / "Worker.py"
        self.worker.write_text(WORKER, encoding="utf-8")
        put(self.guard / "Status.json", {"status": "settled", "pending_capture_batches": 0, "scope": "synthetic",
                                         "reason": "no eligible progress-qualified successor cohort"})
        put(self.store / "GapRepairBudget.json", [{"job": "gap-" + "0" * 64, "started": 1.0, "reserved": 2, "calls": 2}])

    def executions(self):
        path = self.workspace / "Executions.txt"
        return path.read_text(encoding="utf-8").splitlines() if path.exists() else []

    def tool(self, script, expected=0, **flags):
        argv = [part for key, value in flags.items() for part in ([f"--{key}"] if value is True else [f"--{key}", str(value)])]
        result = subprocess.run([sys.executable, "-B", str(script), *argv], env=self.env, cwd=self.root, capture_output=True, text=True, timeout=60)
        require(result.returncode == expected, f"{script.name}: exit {result.returncode}: {result.stdout} {result.stderr[-1500:]}")
        return json.loads(result.stdout)

    def batch(self, revision, gaps):
        """Publish the ranked batch that the intake of this source revision would otherwise make with a reader."""
        source = self.workspace / "Checkouts" / revision
        pin = file_digest(self.workspace / "Parts" / "Synthetic.SLDPRT")
        runner = dict(root=str(source), revision=revision, reader=self.reader, working_only=True)
        key = record_digest(dict(sources=[pin], runner=runner, rank=record_digest([])))[:24]
        rows = [dict(gap=f"synthetic gap {n}", stage="synthetic", reason="synthetic", owner="synthetic", files=1, designs=1,
                     blocked=[], sources=[pin], usable_sources=[pin]) for n in range(gaps)]
        folder = self.workspace / "Intake" / "Batches" / key
        folder.mkdir(parents=True, exist_ok=True)
        ranking = put(folder / "Ranking.json", dict(schema_version=1, capture_authorized=False, reader_revision=self.reader["revision"], ranked=rows, parts={pin: {}}))
        put(folder / "Selection.json", dict(schema_version=1, capture_authorized=False, ranking_sha256=ranking, experiments={}, batches={},
            decisions=[dict(row, decision="retained_controls", next="synthetic", recipe=None, capture_authorized=False) for row in rows]))

    def generation(self, name, revision, *, gaps=1, fault=None, refused=(), seconds=0):
        directory = self.workspace / "generations" / name
        directory.mkdir(parents=True)
        self.batch(revision, gaps)
        registry, gap, repair, supervisor = (self.guard / f for f in ("Registry.json", "Gap.json", "Repair.json", "SupervisorConfig.json"))
        registry_pin = put(registry, {"reader_revision": self.reader["revision"], "output": str(self.workspace / "Registry")})
        command = [sys.executable, "-B", str(self.worker), str(self.workspace), str(seconds)]
        gap_pin = put(gap, dict(
            store=str(self.store), stop_marker=str(self.guard / "Stop.json"), timeout_seconds=60,
            intake=dict(folder=str(self.workspace / "Parts"), state=str(self.workspace / "Intake"), revision=revision, reader=self.reader),
            workers={"retained_controls": command} | ({"not_an_offline_decision": command} if fault == "held" else {})))
        refuse = [sys.executable, "-c", "raise SystemExit(97)"]
        repair_pin = put(repair, dict(
            gap_config=str(gap), registry_config=str(registry), repo=str(self.workspace),
            worktrees=str(self.workspace / "RepairWork"), dispatcher=refuse, agent_command=refuse,
            reserved=str(self.workspace / "Reserved.json"), max_calls=MAX_CALLS))
        put(supervisor, dict(
            revision=revision, output=str(self.installation / "Output"), workers={},
            snapshot="0" * 64 if fault == "crash" else file_digest(self.guard / "Status.json"),
            gap_progress=dict(config=str(gap), sha256=gap_pin), gap_repairs=dict(config=str(repair), sha256=repair_pin)))
        files = [supervisor, gap, repair, registry]
        manifest = directory / "Manifest.json"
        manifest_pin = put(manifest, dict(supervisor=str(supervisor), registry_binding=dict(path=str(registry), sha256=registry_pin), files=[
            dict(original=str(path), backup=path.name, sha256=file_digest(path)) for path in files]))
        self.tool(HERE / "GapRecoveryBackup.py", manifest=manifest, **{"manifest-sha256": manifest_pin,
                  "live-root": self.installation, "destination": directory / "config-backup"})
        source, baseline, baseline_pin, inventory = exposure_fixture(directory)
        with closing(sqlite3.connect(source)) as db, db:
            for slot in refused:
                db.execute("INSERT INTO refused VALUES (?,?,?)", (baseline_pin, slot, "pending"))
        inventory["refused"] = sorted([*inventory["refused"], *([baseline_pin, slot, "pending"] for slot in refused)])
        store_pin = digest(canonical(inventory))
        exposure = directory / "exposure-backup.sqlite"
        receipt = self.tool(self.inspector / "BackupExposure.py", source=source, output=exposure, baseline=baseline,
                            **{"baseline-sha256": baseline_pin, "store-sha256": store_pin})
        baseline.replace(directory / "Baseline.json")
        checkpoint_pin = put(directory / "Checkpoint.json", dict(manifest_sha256=manifest_pin, file_sha256=receipt["sha256"],
                             baseline_sha256=baseline_pin, store_sha256=store_pin))
        self.tool(HERE / "GapPairedRecovery.py", checkpoint=directory / "Checkpoint.json", baseline=directory / "Baseline.json",
                  inspector=self.inspector / "InspectExposureBackup.py", destination=directory / "stage",
                  **{"checkpoint-sha256": checkpoint_pin, "config-backup": directory / "config-backup", "exposure-backup": exposure,
                     "inspector-sha256": file_digest(self.inspector / "InspectExposureBackup.py"), "installation-root": self.installation})
        custody = put(directory / "Custody.json", dict(scope=SCOPE, checkpoint_sha256=checkpoint_pin,
                      pending_claims={"pending": "a" * 64}, reservations={"reserve": "b" * 64}))
        self.roster[name] = dict(pairing_sha256=file_digest(directory / "stage" / "Pairing.json"),
                                 checkpoint_sha256=checkpoint_pin, custody_sha256=custody)
        for path in files:
            path.unlink()

    def seal(self):
        self.catalog = put(self.workspace / "Generations.json", dict(scope=SCOPE, generations=self.roster))

    def command(self, action, **flags):
        values = {"workspace": self.workspace, "catalog-sha256": self.catalog, "exclusive-custody": True} | flags
        argv = [part for key, value in values.items() for part in ([f"--{key}"] if value is True else [f"--{key}", str(value)])]
        return [sys.executable, "-B", str(HERE / "GapDeployStaged.py"), action, *argv]

    def run(self, case, status, action, **flags):
        begun = time.monotonic()
        result = subprocess.run(self.command(action, **flags), env=self.env, cwd=self.root, capture_output=True, text=True, timeout=480)
        require(result.stdout.strip(), f"{case}: no report: {result.stderr[-1500:]}")
        report = json.loads(result.stdout)
        self.calls.append(dict(case=case, exit=result.returncode, seconds=round(time.monotonic() - begun, 1), report=report))
        require(report["status"] == status, f"{case}: {report}")
        return report

    def deploy(self, case, status, target, **flags):
        active = self.workspace / "Active.json"
        return self.run(case, status, "deploy", target=target, **{"expected-active": file_digest(active) if active.exists() else "absent"}, **flags)

    def state(self):
        return json.loads((self.installation / "Output" / "Supervisor.json").read_bytes())

    def running(self):
        path = self.installation / "Output" / "Supervisor.sqlite3"
        if not path.exists():
            return False
        try:
            with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db:
                db.execute("BEGIN EXCLUSIVE")
            return False
        except sqlite3.OperationalError:
            return True

    def verify(self, name, jobs):
        """Check the outcome from the files and processes, not from the deployer's own report."""
        require(json.loads((self.workspace / "Active.json").read_bytes())["active"] == name, "active pointer differs")
        stage = self.workspace / "generations" / name / "stage"
        for row in json.loads((stage / "Inventory.json").read_bytes())["files"]:
            require(file_digest(Path(row["original"])) == row["sha256"], "installed configuration differs from " + name)
        settings = json.loads((self.guard / "SupervisorConfig.json").read_bytes())
        state = self.state()
        require(self.running() and state["config"] == record_digest(settings) and state["status"] in ("running", "settled"), "supervisor is not serving " + name)
        progress = json.loads((self.store / "GapProgress.json").read_bytes())
        done = self.executions()
        require(len(done) == len(set(done)) == jobs, f"expected {jobs} single executions, found {done}")
        require(progress["discovery"]["verified_results"] == (2 if name == "b" else 1), "verified work was lost")
        source = self.workspace / "Checkouts" / settings["revision"]
        require(subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip() == settings["revision"], "source revision differs")
        reader = Path(self.reader["root"])
        require(subprocess.check_output(["git", "-C", str(reader), "rev-parse", "HEAD"], text=True).strip() == self.reader["revision"]
                and not subprocess.check_output(["git", "-C", str(reader), "status", "--porcelain", "--untracked-files=all", "--", "src"]), "reader differs")
        probe = ("import sys; from pathlib import Path; root = Path(sys.argv[1]); sys.path.insert(0, str(root));"
                 "import convert, interchange, convert.adapters.solidworks;"
                 "names = [m for n, m in sys.modules.items() if n.split('.')[0] in ('convert', 'interchange')];"
                 "assert all(Path(m.__file__).resolve().is_relative_to(root) for m in names if getattr(m, '__file__', None)); print(len(names))")
        self.reader_modules = int(subprocess.check_output([sys.executable, "-I", "-B", "-c", probe, str(reader / "src")], text=True, cwd=self.root))
        return state["pid"]

    def budget(self):
        return sum(r["reserved"] if r["calls"] is None else r["calls"] for r in json.loads((self.store / "GapRepairBudget.json").read_bytes()))

    def kill(self):
        end_tree(self.state()["pid"])
        deadline = time.monotonic() + 20
        while self.running():
            require(time.monotonic() < deadline, "killed supervisor still owns its lock")
            time.sleep(.2)

    def finish(self):
        if self.running():
            put(self.guard / "Stop.json", {"owner": "check"})
            deadline = time.monotonic() + 90
            while self.running() and time.monotonic() < deadline:
                time.sleep(.5)
        require(not self.running(), "a synthetic supervisor is still running")


def busy(s):
    s.generation("a", s.revisions[0], seconds=50)
    s.generation("b", s.revisions[1])
    s.seal()
    report = s.deploy("long first work is not a fault", "deployed", "a", **{"health-seconds": 30})
    require(report["first_work_finished"] is False, "unfinished work was reported as finished")
    first = s.state()["pid"]
    s.run("recovery leaves a busy supervisor alone", "healthy", "recover")
    require(s.state()["pid"] == first and s.running(), "a busy supervisor was restarted")
    process = paused(s, "b", "stopping")
    end_tree(process.pid)
    process.wait(10)
    s.run("recovery of a deployment killed before the pointer moved", "recovered", "recover")
    require(json.loads((s.workspace / "Active.json").read_bytes())["active"] == "a", "an unfinished deployment moved the pointer")


def lifecycle(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    s.verify("a", 1)
    s.deploy("automatic cutover to the next source revision", "deployed", "b")
    first = s.verify("b", 2)
    s.run("repeated recovery leaves a healthy supervisor alone", "healthy", "recover")
    require(s.verify("b", 2) == first, "a healthy supervisor was restarted")
    s.kill()
    s.run("recovery after the supervisor was killed", "recovered", "recover")
    require(s.verify("b", 2) != first, "supervisor was not restarted")
    require(s.budget() == 2, "a restart changed the call budget")
    put(s.guard / "Stop.json", {"owner": "operator"})
    s.run("operator stop is respected by recovery", "stopped", "recover")
    s.deploy("operator stop is respected by deployment", "blocked", "a")


def failing(fault):
    def scenario(s):
        s.generation("a", s.revisions[0])
        s.generation("bad", s.revisions[1], fault=fault)
        s.seal()
        s.deploy("first deployment", "deployed", "a")
        report = s.deploy("failed candidate returns to its predecessor", "rolled_back", "bad")
        require(report["failed_generation"] == "bad" and report["fault"], "failure cause is missing")
        s.verify("a", 1)
        require(s.budget() == 2, "rollback changed the call budget")
    return scenario


def loss(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    s.deploy("automatic cutover", "deployed", "b")
    with closing(sqlite3.connect(s.installation / "Exposure.sqlite")) as db, db:
        db.execute("INSERT INTO refused VALUES ('later','slot','pending')")
    s.run("scheduled recovery refreshes the runtime backup", "healthy", "recover")
    status = file_digest(s.guard / "Status.json")
    s.kill()
    shutil.rmtree(s.installation)
    shutil.rmtree(s.workspace / "Checkouts", onexc=lambda call, path, _: (os.chmod(path, 0o700), call(path)))
    report = s.run("recovery after the installation and source were lost", "recovered", "recover")
    require(report["source_rebuilt"] and report["reader_rebuilt"] and report["budget_closed"] and "Guard/Status.json" in report["restored"], "loss was not repaired from backups")
    s.verify("b", 2)
    require(file_digest(s.guard / "Status.json") == status, "guard status bytes differ")
    require(s.budget() == MAX_CALLS, "a restored budget still allows model calls")
    with closing(sqlite3.connect(s.installation / "Exposure.sqlite")) as db:
        require(db.execute("SELECT COUNT(*) FROM refused WHERE baseline='later'").fetchone() == (1,), "later exposure history was lost")


def paused(s, target, phase):
    active = s.workspace / "Active.json"
    process = subprocess.Popen(s.command("deploy", target=target, **{"expected-active": file_digest(active), "pause-at": phase}),
                               env=s.env, cwd=s.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    marker = s.workspace / "Deploy" / ("Paused-" + phase)
    deadline = time.monotonic() + 120
    while not marker.exists():
        require(process.poll() is None and time.monotonic() < deadline, "deployment did not reach " + phase)
        time.sleep(.2)
    return process


def interrupted(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    process = paused(s, "b", "installing")
    s.deploy("concurrent deployment refused", "blocked", "a")
    end_tree(process.pid)
    process.wait(10)
    (s.workspace / ".CutoverLock").mkdir()
    s.deploy("deployment over an interrupted one refused", "blocked", "a")
    s.run("recovery finishes a deployment killed after the pointer moved", "recovered", "recover")
    s.verify("b", 2)
    require(not (s.workspace / ".CutoverLock").exists(), "abandoned lock remains")


def interrupted_failing(s):
    s.generation("a", s.revisions[0])
    s.generation("bad", s.revisions[0], fault="crash")
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    process = paused(s, "bad", "installing")
    end_tree(process.pid)
    process.wait(10)
    s.run("recovery rolls back a failing candidate whose deployment was killed", "rolled_back", "recover")
    s.verify("a", 1)


def refused(s):
    s.generation("a", s.revisions[0])
    s.generation("bad", s.revisions[0], fault="crash", refused=("later-slot",))
    s.generation("fixed", s.revisions[1], refused=("later-slot",))
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    baseline = json.loads((s.workspace / "generations/bad/Checkpoint.json").read_bytes())["baseline_sha256"]
    with closing(sqlite3.connect(s.installation / "Exposure.sqlite")) as db, db:
        db.execute("INSERT INTO refused VALUES (?,?,?)", (baseline, "later-slot", "pending"))
    report = s.deploy("rollback that would withdraw history is held", "held", "bad")
    require("would withdraw" in report["rollback_fault"], "held for another reason")
    require(not s.running() and (s.guard / "Stop.json").exists(), "a held installation is not stopped")
    require(json.loads((s.workspace / "Active.json").read_bytes())["active"] == "bad", "a refused rollback moved the pointer")
    s.deploy("a corrected candidate deploys forward from the hold", "deployed", "fixed")
    s.verify("fixed", 1)


SCENARIOS = dict(busy=busy, lifecycle=lifecycle, crash=failing("crash"), held=failing("held"), loss=loss, interrupted=interrupted,
                 interruptedfailing=interrupted_failing, refused=refused)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--revision", action="append", required=True, help="installed supervisor revision, then the candidate revision")
    parser.add_argument("--reader-revision", required=True)
    parser.add_argument("--only", action="append", choices=sorted(SCENARIOS))
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), help=argparse.SUPPRESS)
    args = parser.parse_args()
    root, repo = args.output.resolve(), args.repo.resolve(strict=True)
    packs = root / "Packs" / "KitRecoveryRehearsals" / "smoke-packs"
    if args.scenario:
        s = Scenario(root / args.scenario, args.scenario, packs / "SourceBackups", [*args.revision, args.reader_revision], repo)
        error = None
        try:
            SCENARIOS[args.scenario](s)
        except Exception as failure:
            error = f"{type(failure).__name__}: {failure}"
        finally:
            s.finish()
        put(root / (args.scenario + ".json"), dict(result="FAIL" if error else "PASS", error=error, cases=s.calls, reader_modules_checked=getattr(s, "reader_modules", None)))
        if not error:
            # Rebuildable from the packs; the receipts, stores and logs stay.
            shutil.rmtree(s.workspace / "Checkouts", onexc=lambda call, path, _: (os.chmod(path, 0o700), call(path)))
        return 1 if error else 0
    require(len(args.revision) == 2, "two revisions are required")
    packs.mkdir(parents=True)
    for role, revision in [*(("supervisor", r) for r in args.revision), ("reader", args.reader_revision)]:
        result = subprocess.run([sys.executable, "-B", str(HERE / "GapDeployStaged.py"), "backup-source", "--workspace", str(packs), "--repository", str(repo),
                                 "--role", role, "--revision", revision, "--exclusive-custody"], env=dict(os.environ, USERPROFILE=str(root / "Packs")), capture_output=True, text=True)
        require(result.returncode == 0, "source backup failed: " + result.stdout + result.stderr[-1500:])
    names = args.only or list(SCENARIOS)
    common = [sys.executable, "-B", str(Path(__file__).resolve()), "--repo", str(repo), "--output", str(root)]
    common += ["--reader-revision", args.reader_revision]
    common += [part for revision in args.revision for part in ("--revision", revision)]
    with ThreadPoolExecutor(len(names)) as pool:
        ends = list(pool.map(lambda name: subprocess.run([*common, "--scenario", name], capture_output=True, text=True), names))
    results = {name: json.loads((root / (name + ".json")).read_bytes()) if (root / (name + ".json")).exists()
               else dict(result="FAIL", error=end.stderr[-1500:]) for name, end in zip(names, ends)}
    failed = [name for name, value in results.items() if value["result"] != "PASS"]
    proof = dict(result="FAIL" if failed else "PASS", failed=failed, scenarios=results, supervisor_revisions=args.revision, reader_revision=args.reader_revision,
                 program_sha256={name: file_digest(HERE / name) for name in ("GapDeployStaged.py", "GapPromoteStaged.py", "GapPairedRecovery.py", "GapRecoveryBackup.py")},
                 tool_revision=subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip(),
                 synthetic_only=True, live_changes=0, native_launches=0, model_calls=0, native_acceptance="not_established")
    put(root / "Proof.json", proof)
    print(json.dumps(dict(result=proof["result"], failed={name: results[name]["error"] for name in failed},
                          cases=sum(len(value.get("cases", ())) for value in results.values()))))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
