# SPDX-License-Identifier: MIT
"""Exercise deployment, rollback and recovery with real supervisor processes and synthetic work."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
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

# Stops a real program just before or after it publishes the pointer, when its lock and its temporary files exist.
HOLD = '''import importlib, sys, time
from pathlib import Path
folder, module, side, marker = sys.argv[1:5]
sys.path.insert(0, folder)
import GapPromoteStaged
publish = GapPromoteStaged.publish_pointer
def held(*values):
    if side == "after":
        publish(*values)
    Path(marker).touch()
    while not Path(marker + ".go").exists():
        time.sleep(.1)
    if side == "before":
        publish(*values)
GapPromoteStaged.publish_pointer = held
sys.argv = [module, *sys.argv[5:]]
sys.exit(importlib.import_module(module).main())
'''

# Stops a real recovery after the first store file that it restores.
STALL = '''import sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
marker = Path(sys.argv[2])
import GapDeployStaged
publish = GapDeployStaged.publish
def stalled(path, value):
    publish(path, value)
    if "Store" in path.parts:
        marker.touch()
        while True:
            time.sleep(1)
GapDeployStaged.publish = stalled
sys.argv = ["GapDeployStaged", *sys.argv[3:]]
sys.exit(GapDeployStaged.main())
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
        self.revisions, self.calls, self.roster, self.held = revisions[:2], [], {}, []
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

    def wait(self, process, marker):
        deadline = time.monotonic() + 120
        while not marker.exists():
            require(process.poll() is None and time.monotonic() < deadline, "the program did not reach " + marker.name)
            time.sleep(.2)

    def hold(self, side, module, *argv):
        """Start a real program and return when it is held at the publication of the pointer."""
        marker = self.workspace / f"Held-{len(self.held)}"
        process = subprocess.Popen([sys.executable, "-B", "-c", HOLD, str(HERE), module, side, str(marker), *argv],
                                   env=self.env, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.held.append(process)
        self.wait(process, marker)
        return process, marker

    def stall(self):
        """Start a real recovery and kill it after it restored one file of the store."""
        marker = self.workspace / "Stalled"
        process = subprocess.Popen([sys.executable, "-B", "-c", STALL, str(HERE), str(marker), *self.command("recover")[3:]],
                                   env=self.env, cwd=self.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.held.append(process)
        self.wait(process, marker)
        killed(process)

    def damage_backups(self, kept):
        """Damage every runtime backup except one, so that recovery must use an older one."""
        for folder in (self.workspace / "RuntimeBackups").iterdir():
            if folder.name != kept:
                (folder / "Guard/Status.json").write_text("{}", encoding="utf-8")

    def until(self, ready, what):
        deadline = time.monotonic() + 120
        while not ready():
            require(time.monotonic() < deadline, what)
            time.sleep(.5)

    def crashes(self):
        """Count the starts of candidates that name an unknown guard status."""
        return (self.installation / "Output/Launch.log").read_text(encoding="utf-8", errors="replace").count("unreviewed guard snapshot\n")

    def promoter(self, action, target):
        active = self.workspace / "Active.json"
        return [action, "--workspace", str(self.workspace), "--catalog-sha256", self.catalog, "--target", target,
                "--expected-active", file_digest(active) if active.exists() else "absent", "--exclusive-custody"]

    def leftovers(self):
        return sorted(str(path.relative_to(self.workspace)) for folder in (self.workspace, self.workspace / "History")
                      for path in folder.iterdir() if path.name.startswith((".pointer-", ".cutover-", ".CutoverLock")))

    def runtime_backup(self):
        """Return the manifest that the journal names, after a check of every byte that it lists."""
        name = json.loads((self.workspace / "Deploy" / "Journal.json").read_bytes())["runtime_backup"]
        folder = self.workspace / "RuntimeBackups" / name
        require(file_digest(folder / "Manifest.json") == name, "runtime backup manifest differs")
        rows = {row["path"]: row["sha256"] for row in json.loads((folder / "Manifest.json").read_bytes())["files"]}
        require(all(file_digest(folder / path) == sha for path, sha in rows.items()), "runtime backup differs from its manifest")
        return name, rows

    def refusals(self):
        with closing(sqlite3.connect(self.installation / "Exposure.sqlite")) as db:
            return set(db.execute("SELECT * FROM refused"))

    def refuse(self, slot):
        with closing(sqlite3.connect(self.installation / "Exposure.sqlite")) as db, db:
            db.execute("INSERT INTO refused VALUES ('later',?,'pending')", (slot,))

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
        for process in self.held:
            if process.poll() is None:
                end_tree(process.pid)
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
    killed(process)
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


def paused(s, target, phase, **flags):
    active = s.workspace / "Active.json"
    expected = file_digest(active) if active.exists() else "absent"
    process = subprocess.Popen(s.command("deploy", target=target, **{"expected-active": expected, "pause-at": phase}, **flags),
                               env=s.env, cwd=s.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    s.wait(process, s.workspace / "Deploy" / ("Paused-" + phase))
    return process


def killed(process):
    end_tree(process.pid)
    process.wait(10)


def interrupted(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    process = paused(s, "b", "installing")
    s.deploy("concurrent deployment refused", "blocked", "a")
    killed(process)
    s.deploy("deployment over an interrupted one refused", "blocked", "a")
    s.run("recovery finishes a deployment killed after the pointer moved", "recovered", "recover")
    s.verify("b", 2)
    process, _ = s.hold("before", "GapDeployStaged", *s.command("deploy", target="a", **{"expected-active": file_digest(s.workspace / "Active.json")})[3:])
    require(len(s.leftovers()) == 2, f"expected a lock and a pointer file, found {s.leftovers()}")
    killed(process)
    s.run("recovery removes the lock and pointer file of its own dead deployment", "recovered", "recover")
    s.verify("b", 2)
    require(not s.leftovers(), f"abandoned files remain: {s.leftovers()}")


def interrupted_failing(s):
    s.generation("a", s.revisions[0])
    s.generation("bad", s.revisions[0], fault="crash")
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    process = paused(s, "bad", "installing")
    killed(process)
    s.run("recovery rolls back a failing candidate whose deployment was killed", "rolled_back", "recover")
    s.verify("a", 1)


def partial(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    s.refuse("before-loss")
    s.run("scheduled recovery refreshes the runtime backup", "healthy", "recover")
    good, rows = s.runtime_backup()
    lost = [next(path for path in rows if path.startswith("Store/objects/")), next(path for path in rows if path.endswith("/evidence.txt"))]
    for path in ("Store/GapRepairBudget.json", *lost):
        (s.installation / path).unlink()
    active = file_digest(s.workspace / "Active.json")
    s.deploy("deployment over lost records refused", "blocked", "b")
    require(s.running() and s.runtime_backup()[0] == good and file_digest(s.workspace / "Active.json") == active, "a refused deployment changed the installation")
    report = s.run("recovery repairs lost records under a running supervisor", "recovered", "recover")
    require(set(lost) <= set(report["restored"]) and report["budget_closed"], f"lost records were not restored: {report}")
    require(all(file_digest(s.installation / path) == rows[path] for path in lost), "restored bytes differ")
    require(s.budget() == MAX_CALLS, "a lost budget reopened model calls")
    require((s.workspace / "RuntimeBackups" / good / "Manifest.json").is_file() and set(rows) <= set(s.runtime_backup()[1]), "a reduced backup replaced the good one")
    s.verify("a", 1)

    (s.installation / "Exposure.sqlite").unlink()
    (s.workspace / "Deploy" / "Journal.json").unlink()
    (s.store / "GapRepairBudget.json").write_text("[{", encoding="utf-8")
    report = s.run("recovery of lost exposures and a cut budget without a journal", "recovered", "recover")
    require(report["budget_closed"] and s.budget() == MAX_CALLS, "an unreadable budget reopened model calls")
    require(("later", "before-loss", "pending") in s.refusals(), "an exposure loss withdrew recorded history")
    s.verify("a", 1)

    put(s.store / "GapRepairBudget.json", [])
    report = s.run("a budget that was created again is not accepted", "recovered", "recover")
    require(report["budget_closed"] and s.budget() == MAX_CALLS, "an empty budget reopened model calls")

    good = s.runtime_backup()[0]
    with closing(sqlite3.connect(s.installation / "Exposure.sqlite")) as db, db:
        db.execute("DELETE FROM refused WHERE baseline='later'")
    for case in ("a shortened exposure history is held", "a repeated recovery still holds it"):
        s.run(case, "held", "recover")
        require(s.runtime_backup()[0] == good and not s.running(), "a shortened history entered a backup or ran")
    require(json.loads((s.workspace / "Active.json").read_bytes())["active"] == "a", "a loss moved the pointer")


def promoters(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    pid = s.state()["pid"]
    process, marker = s.hold("before", "GapPromoteStaged", *s.promoter("cutover", "b"))
    before = s.leftovers()
    require(len(before) == 2, f"expected a lock and a pointer file, found {before}")
    s.run("recovery refused while a standalone promoter runs", "blocked", "recover")
    s.deploy("deployment refused while a standalone promoter runs", "blocked", "b")
    require(s.leftovers() == before, "a live promoter lost its lock or pointer file")
    Path(str(marker) + ".go").touch()
    switched = json.loads(process.communicate(timeout=30)[0])
    require(switched["status"] == "pointer_switched" and not s.leftovers(), f"the standalone promoter failed: {switched}")
    s.run("recovery serves the generation that the promoter activated", "recovered", "recover")
    require(s.verify("b", 2) != pid, "the earlier supervisor still runs")

    process, _ = s.hold("before", "GapPromoteStaged", *s.promoter("rollback", "a"))
    before = s.leftovers()
    killed(process)
    for action in (lambda: s.run("recovery leaves the files of a dead standalone promoter", "blocked", "recover"),
                   lambda: s.deploy("deployment leaves the files of a dead standalone promoter", "blocked", "a")):
        report = action()
        require("standalone-" in report["error"] and s.leftovers() == before, f"foreign files were not kept: {report}")
    shutil.rmtree(s.workspace / ".CutoverLock")
    (s.workspace / ".CutoverLock").mkdir()
    before = s.leftovers()
    report = s.run("recovery leaves a lock without an owner", "blocked", "recover")
    require("unknown promoter" in report["error"] and s.leftovers() == before, "a lock without an owner was removed")
    (s.workspace / ".CutoverLock").rmdir()
    s.run("recovery continues after the operator reconciled the promoter", "healthy", "recover")

    process = paused(s, "a", "installing")
    result = subprocess.run([sys.executable, "-B", str(HERE / "GapPromoteStaged.py"), *s.promoter("cutover", "b")], env=s.env, cwd=s.root, capture_output=True, text=True, timeout=60)
    s.calls.append(dict(case="standalone promoter refused while a deployment runs", exit=result.returncode, seconds=0, report=json.loads(result.stdout)))
    require(result.returncode == 2 and "owns this workspace" in result.stdout, "a promoter ran inside a deployment: " + result.stdout)
    killed(process)


def initial(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    killed(paused(s, "a", "stopping"))
    require(not (s.workspace / "Active.json").exists(), "the pointer moved too early")
    s.deploy("deployment over an interrupted first deployment refused", "blocked", "a")
    process, _ = s.hold("before", "GapDeployStaged", *s.command("recover")[3:])
    require(not (s.workspace / "Active.json").exists() and len(s.leftovers()) == 2, "the first recovery was not held before the pointer")
    killed(process)
    s.run("recovery resumes a first deployment that was killed twice before its pointer", "recovered", "recover")
    s.verify("a", 1)
    require(not s.leftovers() and s.budget() == 2, "abandoned files remain or the budget changed")
    s.run("repeated recovery leaves it alone", "healthy", "recover")


def rollback(s):
    s.generation("a", s.revisions[0])
    s.generation("bad", s.revisions[1], fault="crash")
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    killed(paused(s, "bad", "reverting"))
    require(s.crashes() == 1 and json.loads((s.workspace / "Active.json").read_bytes())["active"] == "bad", "the rollback was not held before the pointer")
    s.deploy("deployment over an interrupted rollback refused", "blocked", "a")
    process, _ = s.hold("after", "GapDeployStaged", *s.command("recover")[3:])
    require(json.loads((s.workspace / "Active.json").read_bytes())["active"] == "a" and s.crashes() == 1, "the resumed rollback started the failed candidate")
    killed(process)
    report = s.run("recovery resumes a rollback that was killed on both sides of its pointer", "rolled_back", "recover")
    require(report["failed_generation"] == "bad" and report["fault"] and s.crashes() == 1, f"the failed candidate ran again or its fault was lost: {report}")
    s.verify("a", 1)
    require(not s.leftovers() and s.budget() == 2, "abandoned files remain or the budget changed")


def shared(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1])
    s.seal()
    s.deploy("one revision serves the supervisor and the reader", "deployed", "a")
    s.verify("a", 1)
    source = Path(s.reader["root"])
    s.kill()
    names = subprocess.check_output(["git", "-C", str(source), "ls-files", "-z", "--", "src"], text=True)
    present = "\0".join(name for name in names.split("\0") if (source / name).is_file())
    subprocess.run(["git", "-C", str(source), "update-index", "-z", "--skip-worktree", "--stdin"], input=present, text=True, check=True)
    shutil.rmtree(source / "src")
    status = subprocess.check_output(["git", "-C", str(source), "status", "--porcelain", "--", "re/automation", "src"])
    require(not status, "the fixture must look clean to git")
    report = s.run("a checkout without its reader files is rebuilt", "recovered", "recover")
    require(report["source_rebuilt"] and report["reader_rebuilt"], f"missing reader files were accepted: {report}")
    s.verify("a", 1)
    s.run("a complete shared checkout is kept", "healthy", "recover")
    for path in (s.workspace / "RuntimeBackups").glob("*/Guard/Status.json"):
        path.write_text("{}", encoding="utf-8")
    report = s.run("damaged backups are reported and do not stop a healthy supervisor", "healthy", "recover")
    require("no intact runtime backup" in report["runtime_backup_error"] and s.running(), f"damaged backups were not reported: {report}")
    s.deploy("deployment without an intact backup refused", "blocked", "b")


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
    log = s.installation / "Output" / "Launch.log"
    size = log.stat().st_size
    s.run("recovery of a refused rollback does not start the failed candidate", "held", "recover")
    require(log.stat().st_size == size, "the failed candidate ran again")
    s.deploy("a corrected candidate deploys forward from the hold", "deployed", "fixed")
    s.verify("fixed", 1)


def store(s):
    s.generation("a", s.revisions[0])
    status = s.guard / "Status.json"
    reviewed = status.read_bytes()
    put(status, json.loads(reviewed) | {"scope": "synthetic, reviewed later"})
    later = status.read_bytes()
    s.generation("next", s.revisions[1])
    status.write_bytes(reviewed)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    older, rows = s.runtime_backup()
    status.write_bytes(later)
    s.refuse("after-older-backup")
    s.deploy("cutover to a generation with a later guard status", "deployed", "next")
    s.refuse("after-every-backup")
    s.kill()
    s.damage_backups(older)
    shutil.rmtree(s.store)
    s.stall()
    require(s.store.is_dir() and not all((s.installation / path).exists() for path in rows), "the restore was not interrupted")
    report = s.run("recovery of a lost store keeps newer records that survived", "recovered", "recover")
    require(report["budget_closed"] and s.budget() == MAX_CALLS, "a lost store reopened model calls")
    require(status.read_bytes() == later, "an older guard status replaced the surviving one")
    require({("later", slot, "pending") for slot in ("after-older-backup", "after-every-backup")} <= s.refusals(), "surviving exposure history was withdrawn")
    require(all((s.installation / path).is_file() for path in rows), "an interrupted restore left files out")
    s.verify("next", 1)


def charges(s, race=False):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1], gaps=2)
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    older = s.runtime_backup()[0]
    budget, report = s.store / "GapRepairBudget.json", s.store / "GapRepairs.json"
    before = budget.read_bytes()
    s.kill()
    put(budget, [*json.loads(before), {"job": "gap-" + "1" * 64, "started": 2.0, "reserved": 3, "calls": 3}])
    s.run("recovery with a later charge", "recovered", "recover")
    s.until(lambda: json.loads(report.read_bytes())["budget"]["charged"] == 5, "the repair pass did not report the later charge")
    s.damage_backups(older)
    budget.write_bytes(before)
    active = file_digest(s.workspace / "Active.json")
    s.deploy("deployment with an older budget than the last repair report refused", "blocked", "b")
    require(s.running() and file_digest(s.workspace / "Active.json") == active, "a refused deployment changed the installation")
    if race:
        killed(paused_recovery(s, "recovering"))
        journal = s.workspace / "Deploy/Journal.json"
        require(json.loads(journal.read_bytes()).get("charge_floor") == 5, "the observed charge floor was lost")
        put(report, json.loads(report.read_bytes()) | {"budget": {"max_calls": MAX_CALLS, "charged": 2}})
        s.run("a lower report after interruption cannot erase observed charges", "recovered", "recover")
        require(s.budget() == MAX_CALLS, "the rewritten report reopened the allowance")
        require("charge_floor" not in json.loads(journal.read_bytes()), "a settled floor still blocks reconciliation")
        s.verify("a", 1)
        return
    result = s.run("recovery closes a budget that lacks reported charges", "recovered", "recover")
    require(result["budget_closed"] and s.budget() == MAX_CALLS, "an older budget reopened model calls")
    pid = s.verify("a", 1)

    s.until(lambda: json.loads(report.read_bytes())["budget"]["charged"] == MAX_CALLS, "the repair pass did not report the closed budget")
    put(report, json.loads(report.read_bytes()) | {"budget": {"max_calls": MAX_CALLS, "charged": 5}})
    put(budget, [row if row["calls"] is not None else row | {"calls": 3} for row in json.loads(budget.read_bytes())])
    s.run("a reconciled reservation stays open", "healthy", "recover")
    require(s.budget() == 5 and s.verify("a", 1) == pid, "a reconciled budget was closed again")


def paused_recovery(s, phase):
    marker = s.workspace / "Deploy" / ("Paused-" + phase)
    marker.unlink(missing_ok=True)
    process = subprocess.Popen(s.command("recover", **{"pause-at": phase}), env=s.env, cwd=s.root,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    s.held.append(process)
    s.wait(process, marker)
    return process


def first_hold(s):
    s.generation("bad", s.revisions[0], fault="crash")
    s.generation("fixed", s.revisions[1])
    s.seal()
    s.deploy("the first generation fails", "held", "bad")
    active = file_digest(s.workspace / "Active.json")
    for phase in ("stopping", "switching"):
        killed(paused(s, "fixed", phase))
        s.run(f"the failed initial generation stays stopped after {phase}", "held", "recover")
        require(file_digest(s.workspace / "Active.json") == active and s.crashes() == 1 and not s.running(),
                "recovery restarted the failed initial generation")
    killed(paused(s, "fixed", "installing"))
    s.run("the correction starts after its pointer moved", "recovered", "recover")
    s.verify("fixed", 1)
    require(s.crashes() == 1, "the failed initial generation started again")


def damaged_copy(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1])
    s.seal()
    killed(paused(s, "a", "switching"))
    older = s.runtime_backup()[0]
    put(s.store / "Added.json", {"record": 1})
    killed(paused_recovery(s, "switching"))
    latest = s.runtime_backup()[0]
    require(older != latest, "the second backup did not change")
    copy = s.workspace / "RuntimeBackups" / latest
    (copy / "Store/Added.json").write_bytes(b"damaged")
    killed(paused_recovery(s, "installing"))
    require(s.runtime_backup()[0] == latest, "a different backup was selected")
    s.run("recovery uses the repaired backup", "recovered", "recover")
    s.verify("a", 1)


def interrupted_hold(s):
    s.generation("bad", s.revisions[0], fault="crash")
    s.generation("fixed", s.revisions[1])
    s.seal()
    killed(paused(s, "bad", "holding", **{"failure-policy": "fix-forward"}))
    s.run("complete interrupted hold before the first stop", "held", "recover")
    require(s.crashes() == 1 and not s.running(), "interrupted hold restarted the first generation")
    killed(paused(s, "fixed", "switching"))
    s.run("interrupted correction leaves initial failure held", "held", "recover")
    s.deploy("explicit correction starts after an interrupted hold", "deployed", "fixed")
    s.verify("fixed", 1)
    require(s.crashes() == 1, "failed initial generation was retried")


def fix_forward(s):
    s.generation("a", s.revisions[0])
    s.generation("bad", s.revisions[0], fault="crash")
    s.generation("worse", s.revisions[1], fault="held")
    s.generation("fixed", s.revisions[1])
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    s.verify("a", 1)
    active = s.workspace / "Active.json"
    journal = s.workspace / "Deploy/Journal.json"
    policy = journal.with_name("FailurePolicy.json")
    mode = {"failure-policy": "fix-forward"}
    report = s.deploy("hold even with a viable predecessor", "held", "bad", **mode)
    pin = file_digest(active)
    require(report["active_sha256"] == pin and report["generation"] == "bad" and report["fault"], str(report))
    def check_hold():
        require(file_digest(active) == pin and s.crashes() == 1 and not s.running()
                and (s.guard / "Stop.json").exists() and s.budget() == 2, "hold, execution or budget changed")
    check_hold()
    s.run("repeat recovery preserves the failed generation", "held", "recover")
    journal.rename(journal.with_suffix(".lost"))
    s.run("a lost journal does not release the hold", "held", "recover")
    policy.rename(policy.with_suffix(".missing"))
    s.run("missing policy cannot release hold", "blocked", "recover")
    policy.with_suffix(".missing").rename(policy)
    saved = policy.read_bytes()
    put(policy, json.loads(saved) | {"failures": {}, "hold": None})
    s.run("older policy cannot erase evidence", "blocked", "recover")
    policy.write_bytes(saved)
    marker = s.guard / "Stop.json"
    previous = marker.read_bytes()
    operator = put(marker, {"owner": "operator"})
    s.run("operator stop remains authoritative", "stopped", "recover")
    s.deploy("correction respects operator stop", "blocked", "fixed")
    require(file_digest(marker) == operator, "operator marker changed")
    marker.write_bytes(previous)
    s.deploy("cannot select the predecessor", "blocked", "a")
    s.deploy("cannot downgrade during correction", "blocked", "fixed", **{"failure-policy": "rollback"})
    s.run("recovery cannot change policy", "blocked", "recover", **mode)
    check_hold()
    for phase in ("stopping", "switching"):
        process = paused(s, "fixed", phase)
        s.held.append(process)
        s.run("custody excludes a concurrent recovery at " + phase, "blocked", "recover")
        killed(process)
        s.run("correction interrupted at " + phase, "held", "recover")
        check_hold()
    report = s.deploy("a failed correction keeps the hold", "held", "worse")
    require("held" in report["fault"] and report["generation"] == "worse", str(report))
    pin = file_digest(active)
    check_hold()
    sources = s.workspace / "Checkouts"
    source = sources / s.revisions[1]
    reader = Path(s.reader["root"])
    require((source / "re/automation").is_dir() and (reader / "src").is_dir(), "missing source before loss")
    sources.rename(s.workspace / "LostCheckouts")
    s.deploy("an earlier failure cannot be retried", "blocked", "bad")
    s.run("neither failed generation starts", "held", "recover")
    check_hold()
    killed(paused(s, "fixed", "installing"))
    require(not source.exists() and not reader.exists(), "failed correction restarted before recovery")
    report = s.run("finish corrected deployment after pointer publication", "recovered", "recover")
    require(report["source_rebuilt"] and report["reader_rebuilt"] and not report["budget_closed"], str(report))
    pid = s.verify("fixed", 1)
    s.run("repeat without restarting the corrected supervisor", "healthy", "recover")
    require(s.verify("fixed", 1) == pid, "healthy recovery restarted the supervisor")
    saved = json.loads(policy.read_bytes())
    require(saved["hold"] is None and set(saved["failures"]) == {"bad", "worse"}
            and saved["failures"]["worse"]["active_sha256"] == pin and s.crashes() == 1
            and s.budget() == 2, "failure evidence or calls changed")


def verify_current(s):
    s.finish()
    supervisor = s.installation / "Output/Supervisor.json"
    progress = s.store / "GapProgress.json"
    state = s.state()
    require(state["status"] == "stopped" and state["workers"]["gap_progress"]["gap_progress_sha256"] == file_digest(progress),
            "stopped supervisor does not attest the final progress")
    script = s.workspace / "Checkouts" / s.revisions[1] / HERE.relative_to(HERE.parents[4]) / "PipelineStatus.py"
    config = s.guard / "Gap.json"
    part = s.workspace / "Parts/Synthetic.SLDPRT"
    current = json.loads((s.workspace / "Intake/Current.json").read_bytes())
    require(current["files"] == {part.name: file_digest(part)}, "synthetic input pin differs")
    budget = file_digest(s.store / "GapRepairBudget.json")

    def report(label, expected, **source):
        doc = s.tool(script, expected, supervisor=supervisor, json=True, **{"model-calls": True}, **source)
        put(s.root / (label + ".json"), doc)
        pipeline = doc["pipeline"]
        require(not doc["register"]["errors"] and not pipeline["complete"] and not pipeline["running"]
                and pipeline["native_acceptance"] == "not_established" and pipeline["next_action"] is None
                and pipeline["supervisor"]["state"] == "stopped", label + " misreported stopped work")
        calls = pipeline["model_calls"]
        require(calls["budget_sha256"] == budget and calls["ledger_settled_calls"] == 2
                and calls["ledger_reserved_calls"] == 0, label + " changed accounting")
        return pipeline

    verified = report("Current", 0, config=config)
    recorded = json.loads(progress.read_bytes())
    require(verified["source"] == "current controller verification" and verified["intake_changed_since_batch"] is False
            and verified["status"] == verified["work_state"] == "stopped"
            and verified["intake"] == {"held": {}, "failure": None}
            and verified["counts_by_state"] == recorded["counts_by_state"] == {"completed": 1}
            and verified["discovery"] == {"verified_results": 1}
            and verified["snapshot"] == recorded["snapshot"]
            and [verified["last_verified_progress"]["id"]] == s.executions(), "current report lost verified work")
    for item in ("Ranking", "Selection"):
        path = s.workspace / "Intake/Batches" / current["batch"] / (item + ".json")
        require(file_digest(path) == verified["snapshot"][item.lower() + "_sha256"], item + " pin differs")
    cached = report("Store", 3, store=s.store)
    require(cached["last_verified_progress"] is None, "cached report claimed verified progress")
    original = part.read_bytes()
    try:
        part.write_bytes(original + b" changed")
        changed = report("Changed", 3, config=config)
        require(changed["intake_changed_since_batch"] and changed["last_verified_progress"] is None,
                "changed intake retained verified progress")
    finally:
        part.write_bytes(original)
    repeat = report("Repeat", 0, config=config)
    require(repeat["supervisor"].pop("seconds_since_update") >= verified["supervisor"].pop("seconds_since_update")
            and repeat == verified and file_digest(s.store / "GapRepairBudget.json") == budget,
            "restoring the input did not restore the report")


def forward(s):
    s.generation("a", s.revisions[0])
    s.generation("bad", s.revisions[0], fault="crash", refused=("later-slot",))
    s.generation("unfit", s.revisions[0])
    s.generation("worse", s.revisions[0], fault="crash", refused=("later-slot",))
    s.generation("fixed", s.revisions[1], refused=("later-slot",))
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    baseline = json.loads((s.workspace / "generations/bad/Checkpoint.json").read_bytes())["baseline_sha256"]
    with closing(sqlite3.connect(s.installation / "Exposure.sqlite")) as db, db:
        db.execute("INSERT INTO refused VALUES (?,?,?)", (baseline, "later-slot", "pending"))
    s.deploy("rollback that would withdraw history is held", "held", "bad")
    active = lambda: json.loads((s.workspace / "Active.json").read_bytes())["active"]
    for phase in ("stopping", "switching"):
        killed(paused(s, "fixed", phase))
        s.run(f"recovery of a corrected deployment killed while {phase} keeps the hold", "held", "recover")
        require(active() == "bad" and s.crashes() == 1 and not s.running(), "the failed candidate started again")
    s.deploy("a corrected candidate that cannot be activated keeps the hold", "held", "unfit")
    require(active() == "bad" and s.crashes() == 1 and not s.running(), "a refused switch started the failed candidate")
    report = s.deploy("a second failing candidate does not return to the first one", "held", "worse")
    require(active() == "worse" and s.crashes() == 2 and report["generation"] == "worse", f"a failed predecessor started again: {report}")
    s.run("recovery of that hold starts neither failed candidate", "held", "recover")
    killed(paused(s, "fixed", "switching"))
    s.run("an interrupted correction of that hold starts neither of them", "held", "recover")
    require(active() == "worse" and s.crashes() == 2 and not s.running(), "a failed candidate started again")
    process, _ = s.hold("after", "GapDeployStaged", *s.command("deploy", target="fixed", **{"expected-active": file_digest(s.workspace / "Active.json")})[3:])
    killed(process)
    require(active() == "fixed", "the pointer did not move")
    s.run("recovery finishes a corrected deployment killed after its pointer moved", "recovered", "recover")
    s.verify("fixed", 1)
    require(s.crashes() == 2, "a failed candidate started again")


def reader(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1])
    s.seal()
    s.deploy("first deployment", "deployed", "a")
    pid = s.state()["pid"]
    parts = s.workspace / "Parts"
    parts.rename(parts.with_name("PartsAway"))
    s.until(lambda: s.state()["workers"]["gap_progress"].get("state") == "held", "no worker was held without its parts")
    report = s.run("a missing watched folder requires recovery", "recovered", "recover")
    require("Inputs/Parts/Synthetic.SLDPRT" in report["restored"], f"parts were not restored: {report}")
    pid = s.verify("a", 1)
    shutil.rmtree(Path(s.reader["root"]) / "src")
    part = s.workspace / "Parts/Arrived.SLDPRT"
    part.write_bytes(b"a second synthetic part, never decoded")
    s.until(lambda: "reader checkout changed" in json.dumps(s.state()["workers"]["gap_progress"].get("wait")), "the gap worker did not stop without its reader")
    part.unlink()
    require(s.running() and s.state()["pid"] == pid, "the supervisor ended before recovery")
    report = s.run("recovery rebuilds a reader that a reporting supervisor lost", "recovered", "recover")
    require(report["reader_rebuilt"] and not report["source_rebuilt"] and not report["budget_closed"], f"missing reader files were accepted: {report}")
    require(s.verify("a", 1) != pid, "the supervisor was not restarted")
    s.run("the rebuilt reader leaves the supervisor alone", "healthy", "recover")


def restart_data(s):
    s.generation("a", s.revisions[0])
    s.generation("b", s.revisions[1])
    s.seal()
    registry = s.workspace / "Registry"
    intake = s.workspace / "Intake"
    parts = s.workspace / "Parts"
    receipt = registry / "Captures/Example/receipt.json"
    receipt.parent.mkdir(parents=True)
    put(receipt, {"revision": 1})
    unrelated = registry / "Captures/Other/receipt.json"
    unrelated.parent.mkdir(parents=True)
    shutil.copyfile(receipt, unrelated)
    history = registry / "History.json"
    put(history, {"revision": 1})
    s.deploy("first deployment", "deployed", "a")
    s.verify("a", 1)
    put(history, {"revision": 2})
    s.run("refresh restart records", "healthy", "recover")
    _, rows = s.runtime_backup()
    require(rows["Inputs/Registry/History.json"] == file_digest(history) and
            "Inputs/Intake/Current.json" in rows and "Inputs/Intake/Intake.sqlite3" not in rows,
            "restart records or lock exclusions differ")
    s.kill()
    for root in (registry, intake, parts):
        root.rename(root.with_name(root.name + "Away"))
    s.deploy("loss blocks cutover before pointer change", "blocked", "b")
    report = s.run("recover all restart directories", "recovered", "recover")
    require(all("Inputs/" + key in report["restored"] for key in
                ("Parts/Synthetic.SLDPRT", "Intake/Current.json", "Registry/History.json")), str(report))
    require(file_digest(history) == rows["Inputs/Registry/History.json"], "latest history was lost")
    s.verify("a", 1)
    s.kill()
    latest = put(history, {"revision": 3})
    read_history = intake / "Reads-new/History.json"
    read_history.parent.mkdir()
    read_pin = put(read_history, {"revision": 3})
    retired = receipt.parent / "Retired/old/receipt.json"
    retired.parent.mkdir(parents=True)
    receipt.rename(retired)
    unrelated.unlink()
    part = parts / "Synthetic.SLDPRT"
    part.unlink()
    report = s.run("repair partial loss beside newer and retired records", "recovered", "recover")
    require(file_digest(read_history) == read_pin and file_digest(history) == latest and retired.exists() and not receipt.exists()
            and file_digest(unrelated) == file_digest(retired)
            and file_digest(part) == rows["Inputs/Parts/Synthetic.SLDPRT"], "surviving history changed")
    s.verify("a", 1)
    s.run("repeat recovery without restarting", "healthy", "recover")


SCENARIOS = dict(interruptedhold=interrupted_hold, fixforward=fix_forward, restartdata=restart_data, busy=busy, lifecycle=lifecycle, crash=failing("crash"), held=failing("held"), loss=loss, interrupted=interrupted,
                 interruptedfailing=interrupted_failing, refused=refused, partial=partial, promoters=promoters, initial=initial,
                 rollback=rollback, shared=shared, store=store, charges=charges, forward=forward, reader=reader,
                 race=lambda s: charges(s, race=True), firsthold=first_hold, damagedcopy=damaged_copy)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--revision", action="append", required=True, help="installed supervisor revision, then the candidate revision")
    parser.add_argument("--reader-revision", required=True)
    parser.add_argument("--parallel", type=int, default=7, help="scenarios that run at the same time")
    parser.add_argument("--verify-current", action="store_true", help="check the restored reporter with --only fixforward")
    parser.add_argument("--only", action="append", choices=sorted(SCENARIOS))
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.verify_current and (args.scenario != "fixforward" if args.scenario else args.only != ["fixforward"]):
        parser.error("--verify-current requires --only fixforward")
    root, repo = args.output.resolve(), args.repo.resolve(strict=True)
    packs = root / "Packs" / "KitRecoveryRehearsals" / "smoke-packs"
    if args.scenario:
        revisions = [args.revision[1]] * 3 if args.scenario == "shared" else [*args.revision, args.reader_revision]
        s = Scenario(root / args.scenario, args.scenario, packs / "SourceBackups", revisions, repo)
        error = None
        try:
            SCENARIOS[args.scenario](s)
            if args.verify_current:
                verify_current(s)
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
    for role, revision in [*(("supervisor", r) for r in args.revision), ("reader", args.reader_revision), ("reader", args.revision[1])]:
        result = subprocess.run([sys.executable, "-B", str(HERE / "GapDeployStaged.py"), "backup-source", "--workspace", str(packs), "--repository", str(repo),
                                 "--role", role, "--revision", revision, "--exclusive-custody"], env=dict(os.environ, USERPROFILE=str(root / "Packs")), capture_output=True, text=True)
        require(result.returncode == 0, "source backup failed: " + result.stdout + result.stderr[-1500:])
    names = args.only or list(SCENARIOS)
    common = [sys.executable, "-B", str(Path(__file__).resolve()), "--repo", str(repo), "--output", str(root)]
    if args.verify_current:
        common.append("--verify-current")
    common += ["--reader-revision", args.reader_revision]
    common += [part for revision in args.revision for part in ("--revision", revision)]
    with ThreadPoolExecutor(min(len(names), args.parallel)) as pool:
        ends = list(pool.map(lambda name: subprocess.run([*common, "--scenario", name], capture_output=True, text=True), names))
    results = {name: json.loads((root / (name + ".json")).read_bytes()) if (root / (name + ".json")).exists()
               else dict(result="FAIL", error=end.stderr[-1500:]) for name, end in zip(names, ends)}
    failed = [name for name, value in results.items() if value["result"] != "PASS"]
    proof = dict(result="FAIL" if failed else "PASS", failed=failed, scenarios=results, supervisor_revisions=args.revision, reader_revision=args.reader_revision,
                 verify_current=args.verify_current,
                 program_sha256={name: file_digest(HERE / name) for name in ("CheckGapDeploy.py", "GapDeployStaged.py", "GapPromoteStaged.py", "GapPairedRecovery.py", "GapRecoveryBackup.py")},
                 tool_revision=subprocess.check_output(["git", "-C", str(HERE), "rev-parse", "HEAD"], text=True).strip(),
                 synthetic_only=True, live_changes=0, native_launches=0, model_calls=0, native_acceptance="not_established")
    put(root / "Proof.json", proof)
    print(json.dumps(dict(result=proof["result"], failed={name: results[name]["error"] for name in failed},
                          cases=sum(len(value.get("cases", ())) for value in results.values()))))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
