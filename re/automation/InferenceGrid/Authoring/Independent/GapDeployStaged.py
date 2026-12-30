# SPDX-License-Identifier: MIT
"""Deploy, roll back and recover a supervised synthetic installation from its paired backups."""
import argparse
from contextlib import closing, contextmanager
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
import GapPromoteStaged as promote
from GapPairedRecovery import canonical_path, file_pin
from GapRecoveryRehearsal import pin
from Records import digest

SUPERVISOR = "re/automation/InferenceGrid/Authoring/SuperviseResearch.py"
# git reads the ignore and attribute files above the tools, and the tools import packages across re/automation.
IGNORES = (".gitattributes", ".gitignore", "re/.gitignore")
TREES = {"supervisor": "re/automation/", "reader": "src/"}
LEFT_OUT = "re/automation/Acceptance/"
OWNER = "GapDeployStaged"
SETTLED = ("completed", "rolled_back", "held")
DATABASES = ("Store/ledger.sqlite3", "Exposure.sqlite")
BUDGET = "Store/GapRepairBudget.json"
KEPT_BACKUPS = 5
STOP_SECONDS = 120
REPORT_SECONDS = 180
FAILURES = (*promote.FAILURES, subprocess.SubprocessError)
EXITS = {"saved": 0, "deployed": 0, "recovered": 0, "healthy": 0, "stopped": 0, "blocked": 2, "held": 3, "rolled_back": 4}


class Blocked(ValueError):
    """Nothing was changed."""


def load(path, default=None):
    for attempt in range(20):
        try:
            return json.loads(path.read_bytes())
        except FileNotFoundError:
            return default
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(.05)


def publish(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = promote.durable_file(path.parent, raw)
    try:
        for attempt in range(20):
            try:
                os.replace(temporary, path)
                return
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(.05)
    finally:
        temporary.unlink(missing_ok=True)


def locked(path):
    if not path.is_file():
        return False
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db:
            db.execute("BEGIN EXCLUSIVE")
        return False
    except sqlite3.OperationalError as error:
        if error.sqlite_errorcode in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            return True
        raise


def environment():
    clean = {key: value for key, value in os.environ.items() if not key.startswith(("GIT_", "GAP_"))}
    return dict(clean, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")


def git(root, *arguments, data=None):
    return subprocess.run(["git", "-C", str(root), *arguments], input=data, capture_output=True,
                          check=True, env=environment(), timeout=120).stdout


def backup_source(repo, revision, role, workspace):
    """Write one pack that rebuilds the supervisor or reader checkout without the original repository."""
    keep = lambda path: path in IGNORES or path.startswith(TREES[role]) and not path.startswith(LEFT_OUT)
    objects = {revision, git(repo, "rev-parse", revision + "^{tree}").decode().strip()}
    for row in git(repo, "ls-tree", "-r", "-t", "-z", revision).split(b"\0"):
        if row:
            meta, name = row.split(b"\t", 1)
            _, kind, identity = meta.decode().split()
            if kind == "tree" or kind == "blob" and keep(name.decode()):
                objects.add(identity)
    raw = git(repo, "pack-objects", "--stdout", "-q", data="".join(sorted(o + "\n" for o in objects)).encode())
    publish(workspace / "SourceBackups" / f"{role}-{revision}.pack", raw)


def source_clean(root, revision):
    try:
        return (git(root, "rev-parse", "HEAD").decode().strip() == revision
                and not git(root, "status", "--porcelain", "--untracked-files=all", "--", "re/automation", "src"))
    except subprocess.SubprocessError:
        return False


class Deployment:
    def __init__(self, workspace, catalog_pin, health_seconds, pause):
        self.workspace = promote.rehearsal_workspace(workspace)
        self.catalog_pin = catalog_pin
        self.roster = promote.load_catalog(self.workspace, catalog_pin)
        self.health_seconds = health_seconds
        self.pause = pause
        self.installation = self.workspace / "Installation"
        self.guard = self.installation / "Guard"
        self.output = self.installation / "Output"
        self.stop_marker = self.guard / "Stop.json"
        self.active = self.workspace / "Active.json"
        self.journal_path = self.workspace / "Deploy" / "Journal.json"
        self.journal = load(self.journal_path, {})

    @contextmanager
    def owner(self):
        self.journal_path.parent.mkdir(exist_ok=True)
        with closing(sqlite3.connect(self.journal_path.parent / "Owner.sqlite3", timeout=0, isolation_level=None)) as db:
            try:
                db.execute("BEGIN EXCLUSIVE")
            except sqlite3.OperationalError as error:
                raise Blocked("another deployment owns this workspace") from error
            self.journal = load(self.journal_path, {})
            yield

    def record(self, phase, **changes):
        self.journal.update(phase=phase, updated=time.time(), **changes)
        publish(self.journal_path, self.journal)
        if self.pause == phase:
            (self.journal_path.parent / ("Paused-" + phase)).touch()
            while True:
                time.sleep(1)

    def pointer(self):
        raw = promote.read_active(self.active)
        if raw is None:
            return None, None
        value = json.loads(raw)
        promote.check_pointer(value, self.roster, self.catalog_pin)
        promote.read_history(self.workspace / "History", self.roster, self.catalog_pin)
        return value, pin(raw)

    def switch(self, action, target, expected):
        result = promote.rehearse(argparse.Namespace(
            action=action, workspace=self.workspace, catalog_sha256=self.catalog_pin, target=target,
            expected_active=expected, exclusive_custody=True))
        if result["status"] != "pointer_switched":
            raise ValueError(f"{action} to {target}: {result['status']}: {result.get('error') or result.get('cleanup_errors')}")

    def operator_stop(self):
        return self.stop_marker.exists() and (load(self.stop_marker) or {}).get("owner") != OWNER

    def stop(self):
        if not self.stop_marker.exists():
            publish(self.stop_marker, {"owner": OWNER, "at": time.time()})
        deadline = time.monotonic() + STOP_SECONDS
        while locked(self.output / "Supervisor.sqlite3"):
            if time.monotonic() > deadline:
                raise ValueError("the supervisor did not stop")
            time.sleep(1)

    def runtime_files(self):
        store = self.installation / "Store"
        rows = [self.guard / "Status.json", *(self.installation / name for name in DATABASES)]
        rows += [path for path in store.rglob("*") if path.is_file() and path.name != "ledger.sqlite3"
                 and not path.name.startswith((".", "ledger.sqlite3-")) and path.suffix not in (".lock", ".tmp", ".partial")]
        return sorted(path for path in rows if path.is_file())

    def backup_runtime(self):
        """Keep the reviewed guard status, work ledger, call budget and exposure rows that no configuration backup holds."""
        home = self.workspace / "RuntimeBackups"
        home.mkdir(exist_ok=True)
        staging = home / (".staging-" + str(os.getpid()))
        for attempt in range(3):
            shutil.rmtree(staging, ignore_errors=True)
            try:
                rows = []
                for path in self.runtime_files():
                    name = path.relative_to(self.installation).as_posix()
                    target = staging / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if name in DATABASES:
                        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=30)) as source, \
                                closing(sqlite3.connect(target)) as copy:
                            source.backup(copy)
                            if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                                raise ValueError(f"{name} failed its integrity check")
                    else:
                        shutil.copyfile(path, target)
                    rows.append({"path": name, "sha256": file_pin(target)})
                break
            except FileNotFoundError:
                if attempt == 2:
                    raise
        publish(staging / "Manifest.json", {"files": rows})
        manifest = file_pin(staging / "Manifest.json")
        target = home / manifest
        if target.exists():
            shutil.rmtree(staging)
        else:
            os.replace(staging, target)
        os.utime(target)
        self.journal["runtime_backup"] = manifest
        publish(self.journal_path, self.journal)
        for old in sorted((p for p in home.iterdir() if promote.hex_pin(p.name)), key=lambda p: p.stat().st_mtime_ns)[:-KEPT_BACKUPS]:
            shutil.rmtree(old)

    def restore_runtime(self, repairs):
        """Restore only what is missing. A restored budget is closed, because later charges are unknown."""
        store = self.installation / "Store"
        name = self.journal.get("runtime_backup")
        folder = self.workspace / "RuntimeBackups" / str(name)
        rows = {}
        if name:
            if file_pin(folder / "Manifest.json") != name:
                raise ValueError("runtime backup manifest pin mismatch")
            rows = {row["path"]: row["sha256"] for row in load(folder / "Manifest.json")["files"]}
        lost = not store.is_dir()
        unknown = lost or BUDGET in rows and not (self.installation / BUDGET).is_file()
        wanted = [path for path in rows if not (self.installation / path).exists()
                  and (lost or not path.startswith("Store/") or path in (BUDGET, "Store/ledger.sqlite3"))]
        if not rows and (lost or not (self.guard / "Status.json").is_file()):
            raise ValueError("the installation is incomplete and no runtime backup exists")
        for path in wanted:
            raw = (folder / path).read_bytes()
            if pin(raw) != rows[path]:
                raise ValueError(f"runtime backup of {path} is damaged")
            if path == BUDGET:
                continue
            publish(self.installation / path, raw)
        if unknown:
            budget = json.loads((folder / BUDGET).read_bytes()) if BUDGET in rows else []
            spent = sum(row["reserved"] if row["calls"] is None else row["calls"] for row in budget)
            if spent < repairs["max_calls"]:
                budget.append({"job": "restored-from-backup", "started": time.time(),
                               "reserved": repairs["max_calls"] - spent, "calls": None})
            publish(self.installation / BUDGET, budget)
        return sorted(wanted), unknown

    def configuration(self, generation):
        stage = self.workspace / "generations" / generation / "stage"
        return {Path(row["original"]): promote.read_regular(canonical_path(stage / row["restored"]))
                for row in load(stage / "Inventory.json")["files"]}

    def restore_source(self, role, revision):
        root = self.workspace / "Checkouts" / revision
        if source_clean(root, revision):
            return root, False
        if root.exists():
            os.replace(root, root.with_name(f"{revision}.damaged-{time.time_ns()}"))
        pack = self.workspace / "SourceBackups" / f"{role}-{revision}.pack"
        if not pack.is_file():
            raise ValueError(f"no {role} source backup for {revision}")
        partial = root.with_name(revision + ".partial")
        shutil.rmtree(partial, ignore_errors=True)
        partial.mkdir(parents=True)
        git(partial, "init", "-q")
        # Paths outside the backup stay absent by design, so git must treat this pack as a partial copy.
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "backup"),
                           ("remote.backup.promisor", "true"), ("remote.backup.url", "unavailable"),
                           ("core.sparseCheckout", "true"), ("core.longpaths", "true"), ("gc.auto", "0")):
            git(partial, "config", key, value)
        (partial / ".git/shallow").write_text(revision + "\n", encoding="ascii", newline="\n")
        (partial / ".git/info/sparse-checkout").write_text("\n".join(["/" + path for path in (*IGNORES, TREES[role])] + ["!/" + LEFT_OUT]) + "\n", encoding="ascii", newline="\n")
        git(partial, "index-pack", "--stdin", "--promisor=backup", data=pack.read_bytes())
        git(partial, "checkout", "-q", "--detach", revision)
        if not source_clean(partial, revision):
            raise ValueError(f"restored source differs from {revision}")
        os.replace(partial, root)
        return root, True

    def install(self, generation):
        """Put the verified staged bytes back at their original paths without replacing newer evidence."""
        promote.verify_generation(self.workspace, generation, self.roster[generation], promote.load_inspector(self.workspace))
        files = self.configuration(generation)
        config = self.guard / "SupervisorConfig.json"
        if config not in files or any(not path.is_relative_to(self.installation) or ".." in path.parts for path in files):
            raise ValueError("generation does not belong to this installation")
        settings = json.loads(files[config])
        repairs = json.loads(files[Path(settings["gap_repairs"]["config"])])
        restored, closed = self.restore_runtime(repairs)
        for folder in (self.output, self.installation / "Store"):
            folder.mkdir(parents=True, exist_ok=True)
        exposure = self.installation / "Exposure.sqlite"
        staged = self.workspace / "generations" / generation / "stage" / "exposure.sqlite"
        if not exposure.is_file():
            publish(exposure, staged.read_bytes())
        else:
            with closing(sqlite3.connect(exposure.as_uri() + "?mode=ro", uri=True)) as current, \
                    closing(sqlite3.connect(staged.as_uri() + "?mode=ro&immutable=1", uri=True)) as backup:
                for table in ("exposure", "frozen", "refused"):
                    rows = f"SELECT * FROM {table}"
                    if set(backup.execute(rows)) - set(current.execute(rows)):
                        raise ValueError(f"installed exposure history lacks {table} rows of this generation")
        for path, raw in files.items():
            if not path.is_file() or path.read_bytes() != raw:
                publish(path, raw)
        source, rebuilt = self.restore_source("supervisor", settings["revision"])
        reader = json.loads(files[Path(settings["gap_progress"]["config"])])["intake"]["reader"]
        evidence = dict(restored=restored, budget_closed=closed, source_rebuilt=rebuilt)
        if Path(reader["root"]) == self.workspace / "Checkouts" / reader["revision"]:
            evidence["reader_rebuilt"] = self.restore_source("reader", reader["revision"])[1]
        else:
            evidence["reader_outside_backup"] = reader["root"]
        return source, settings, evidence

    def serving(self, settings, since):
        """Return the workers of a supervisor that runs these settings and still reports."""
        state = load(self.output / "Supervisor.json", {})
        if state.get("updated", 0) < since or state.get("config") != digest(settings):
            return None
        return {name: state["workers"].get(name, {}) for name in ("gap_progress", "gap_repairs")}

    def health(self, settings, since, child):
        """Return a fault and whether the first work finished. Long work is not a fault while the supervisor reports."""
        deadline = time.monotonic() + self.health_seconds
        while time.monotonic() < deadline:
            if child.poll() is not None:
                return f"supervisor exited with {child.returncode}", False
            workers = self.serving(settings, since)
            if workers:
                for name, worker in workers.items():
                    if worker.get("state") == "held":
                        return f"{name} held: {worker.get('detail') or worker.get('summary')}", False
                if (all(worker.get("state") == "waiting" for worker in workers.values())
                        and workers["gap_progress"].get("exit") == 0
                        and "charged" in workers["gap_repairs"].get("summary", "")):
                    return None, True
            time.sleep(1)
        workers = self.serving(settings, max(since, time.time() - REPORT_SECONDS))
        if workers and all(worker.get("state") in ("starting", "running", "ready", "waiting") for worker in workers.values()):
            return None, False
        return "supervisor did not become healthy in time", False

    def keep_runtime(self):
        try:
            self.backup_runtime()
            return {}
        except FAILURES as error:
            return dict(runtime_backup_error=str(error) or type(error).__name__)

    def start(self, generation):
        source, settings, evidence = self.install(generation)
        self.record("starting", generation=generation)
        if self.operator_stop():
            raise ValueError("an operator stop marker appeared")
        self.stop_marker.unlink(missing_ok=True)
        since = time.time()
        with (self.output / "Launch.log").open("ab") as log:
            child = subprocess.Popen(
                [sys.executable, "-B", str(source / SUPERVISOR), str(self.guard / "SupervisorConfig.json")],
                cwd=self.installation, stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=environment(),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        fault, finished = self.health(settings, since, child)
        return fault, dict(evidence, first_work_finished=finished)

    def settle(self, revertible):
        """Start the active generation. A failed cutover returns to its predecessor when no evidence would be lost."""
        value, active_pin = self.pointer()
        generation = value["active"]
        try:
            fault, evidence = self.start(generation)
        except FAILURES as error:
            fault, evidence = str(error) or type(error).__name__, {}
        if fault is None:
            self.record("completed", generation=generation, fault=None)
            return dict(status="deployed", generation=generation, active_sha256=active_pin, **evidence, **self.keep_runtime())
        self.stop()
        held = dict(status="held", generation=generation, fault=fault, active_sha256=active_pin)
        if not (revertible and value["action"] == "cutover") or self.operator_stop():
            self.record("held", fault=fault)
            return held
        self.record("reverting", generation=generation, fault=fault)
        prior = value["previous_active"]
        try:
            self.switch("rollback", prior, active_pin)
            active_pin = self.pointer()[1]
            second, evidence = self.start(prior)
        except FAILURES as error:
            second, evidence = str(error) or type(error).__name__, {}
        if second is None:
            self.record("rolled_back", generation=prior, fault=fault)
            return dict(status="rolled_back", generation=prior, failed_generation=generation, fault=fault,
                        active_sha256=active_pin, **evidence, **self.keep_runtime())
        self.stop()
        self.record("held", generation=self.pointer()[0]["active"], fault=fault, rollback_fault=second)
        return dict(held, generation=self.journal["generation"], active_sha256=self.pointer()[1], rollback_fault=second)

    def deploy(self, target, expected):
        with self.owner():
            if self.journal and self.journal["phase"] not in SETTLED:
                raise Blocked(f"deployment interrupted while {self.journal['phase']}; run recover first")
            if self.operator_stop():
                raise Blocked("an operator stop marker is present")
            value, active_pin = self.pointer()
            if (active_pin or "absent") != expected:
                raise Blocked("active generation differs from the expected pin")
            if target not in self.roster or value and value["active"] == target:
                raise Blocked("target is unknown or already active")
            if not (self.guard / "Status.json").is_file() or not (self.installation / "Store").is_dir():
                raise Blocked("the installation is incomplete; run recover first")
            self.record("stopping", generation=target)
            self.stop()
            self.backup_runtime()
            self.record("switching")
            try:
                self.switch("cutover" if value else "initialize", target, expected)
            except ValueError as error:
                if self.pointer()[1] != active_pin:
                    raise
                if value is None:
                    self.record("held", fault=str(error))
                    return dict(status="held", generation=None, fault=str(error))
                self.record("starting", generation=value["active"], fault=str(error))
                result = self.settle(False)
                return dict(result, status="rolled_back" if result["status"] == "deployed" else "held",
                            failed_generation=target, fault=str(error))
            self.record("installing")
            return self.settle(True)

    def recover(self):
        """Safe to repeat. It returns at once when the active generation already runs."""
        with self.owner():
            if self.operator_stop():
                return dict(status="stopped", reason="an operator stop marker is present")
            phase = self.journal.get("phase")
            interrupted = phase not in SETTLED
            if interrupted:
                # The owner lock proves that the process which left these behind has ended.
                lock = self.workspace / ".CutoverLock"
                if lock.is_dir():
                    lock.rmdir()
                for folder in (self.workspace, self.workspace / "History"):
                    for leftover in folder.glob(".pointer-*"):
                        leftover.unlink()
            value, active_pin = self.pointer()
            if value is None:
                raise Blocked("no generation was ever activated")
            generation = value["active"]
            files = self.configuration(generation)
            settings = json.loads(files[self.guard / "SupervisorConfig.json"])
            if (phase in ("completed", "rolled_back") and locked(self.output / "Supervisor.sqlite3")
                    and not self.stop_marker.exists()
                    and all(path.is_file() and path.read_bytes() == raw for path, raw in files.items())):
                workers = self.serving(settings, time.time() - REPORT_SECONDS)
                if workers:
                    # The supervisor repeats a held worker itself, so a restart would only lose its place.
                    return dict(status="healthy", generation=generation, active_sha256=active_pin,
                                held_workers=[name for name, worker in workers.items() if worker.get("state") == "held"], **self.keep_runtime())
            revertible = (interrupted or phase == "held") and self.journal.get("generation") == generation
            self.record("installing" if revertible else "recovering", generation=generation)
            if self.guard.is_dir():
                self.stop()
            result = self.settle(revertible)
            return dict(result, status="recovered") if result["status"] == "deployed" else result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("backup-source", "deploy", "recover"))
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--catalog-sha256")
    parser.add_argument("--target")
    parser.add_argument("--expected-active")
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--revision")
    parser.add_argument("--role", choices=sorted(TREES), default="supervisor")
    parser.add_argument("--health-seconds", type=int, default=180)
    parser.add_argument("--exclusive-custody", action="store_true")
    parser.add_argument("--pause-at", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if not args.exclusive_custody:
            raise Blocked("--exclusive-custody is required")
        if args.action == "backup-source":
            if not promote.hex_pin(args.revision, 40):
                raise Blocked("a full revision is required")
            backup_source(args.repository.resolve(strict=True), args.revision, args.role, promote.rehearsal_workspace(args.workspace))
            result = dict(status="saved", role=args.role, revision=args.revision)
        else:
            work = Deployment(args.workspace, args.catalog_sha256, args.health_seconds, args.pause_at)
            result = work.deploy(args.target, args.expected_active) if args.action == "deploy" else work.recover()
    except Blocked as error:
        result = dict(status="blocked", error=str(error))
    except FAILURES as error:
        result = dict(status="held", error=str(error) or type(error).__name__)
    print(json.dumps(result))
    return EXITS[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
