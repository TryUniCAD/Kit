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
import uuid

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
LEDGER = "Store/ledger.sqlite3"
DATABASES = (LEDGER, "Exposure.sqlite")
BUDGET = "Store/GapRepairBudget.json"
REPAIR_REPORT = "Store/GapRepairs.json"
RESTORED = "restored-from-backup"
STATUS = "Guard/Status.json"
KEPT_BACKUPS = 5
STOP_SECONDS = 120
REPORT_SECONDS = 180
FAILURES = (*promote.FAILURES, subprocess.SubprocessError)
EXITS = {"saved": 0, "deployed": 0, "recovered": 0, "healthy": 0, "stopped": 0, "blocked": 2, "held": 3, "rolled_back": 4}


class Blocked(ValueError):
    """Nothing was changed."""


class RuntimeLoss(ValueError):
    """The installation lacks records that an earlier backup holds, so it must not become the newest backup."""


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
                          check=True, env=dict(environment(), GIT_OPTIONAL_LOCKS="0"), timeout=120).stdout


def belongs(role, path):
    return path in IGNORES or path.startswith(TREES[role]) and not path.startswith(LEFT_OUT)


def backup_source(repo, revision, role, workspace):
    """Write one pack that rebuilds the supervisor or reader checkout without the original repository."""
    objects = {revision, git(repo, "rev-parse", revision + "^{tree}").decode().strip()}
    for row in git(repo, "ls-tree", "-r", "-t", "-z", revision).split(b"\0"):
        if row:
            meta, name = row.split(b"\t", 1)
            _, kind, identity = meta.decode().split()
            if kind == "tree" or kind == "blob" and belongs(role, name.decode()):
                objects.add(identity)
    raw = git(repo, "pack-objects", "--stdout", "-q", data="".join(sorted(o + "\n" for o in objects)).encode())
    publish(workspace / "SourceBackups" / f"{role}-{revision}.pack", raw)


def source_intact(root, revision, role):
    """Compare the files of one role with the revision. A sparse checkout reports missing files of another role as clean."""
    try:
        if (git(root, "rev-parse", "HEAD").decode().strip() != revision
                or git(root, "status", "--porcelain", "--untracked-files=all", "--", TREES[role], *IGNORES)):
            return False
        wanted = {name for name in git(root, "ls-tree", "-r", "--name-only", "-z", revision).decode().split("\0") if belongs(role, name)}
        # Only the tag H means that git compared the file. Other tags make git report a missing or changed file as clean.
        compared = {row[2:] for row in git(root, "ls-files", "-v", "-z").decode().split("\0") if row.startswith("H ")}
        return any(name.startswith(TREES[role]) for name in wanted) and wanted <= compared
    except subprocess.SubprocessError:
        return False


def durable(path, rows, root):
    """Return whether a stored file must outlive its backup. Unfinished attempts and repair work may drop their files."""
    parts = path.split("/")
    if parts[:2] == ["Store", "gap-attempts"]:
        return "/".join(parts[:3]) + "/result.json" in rows
    if parts[:2] == ["Store", "gap-repairs"]:
        return parts[-1] == "RecipeRuns.json" or "Usage" in parts or not (root / "/".join(parts[:3])).is_dir()
    return True


def spent(budget):
    return sum(row["reserved"] if row["calls"] is None else row["calls"] for row in budget)


def read_budget(path):
    """Return the charges, or None when the file is missing or unreadable."""
    try:
        rows = load(path)
        spent(rows)
        return rows
    except (ValueError, KeyError, TypeError):
        return None


def merged_budget(kept, current):
    """Keep every charge of both lists. A charge that both hold keeps its larger settled amount."""
    rows = {(row["job"], row["started"]): row for row in kept}
    for row in current:
        old = rows.get((row["job"], row["started"]))
        if not old or old["calls"] is None or row["calls"] is not None and row["calls"] > old["calls"]:
            rows[row["job"], row["started"]] = row
    return sorted(rows.values(), key=lambda row: row["started"])


def reported_charges(root):
    return (load(root / REPAIR_REPORT, {}).get("budget") or {}).get("charged", 0)


def budget_loss(folder, rows, root):
    # The report is read first, because a running repair pass writes its charges to the budget before it reports them.
    charged = reported_charges(root)
    current = read_budget(root / BUDGET)
    if current is None and (BUDGET in rows or (root / BUDGET).exists()):
        return "the call budget is missing or unreadable"
    if BUDGET in rows:
        kept = json.loads((folder / BUDGET).read_bytes())
        if merged_budget(kept, current) != sorted(current, key=lambda row: row["started"]):
            return "the call budget lacks recorded charges"
    if charged > spent(current or []):
        return "the call budget lacks the charges of the last repair report"
    return None


def database_loss(name, folder, root):
    """Work jobs can be retired, but their event log only grows. Exposure rows are never withdrawn."""
    try:
        with closing(sqlite3.connect((folder / name).as_uri() + "?mode=ro&immutable=1", uri=True)) as kept, \
                closing(sqlite3.connect((root / name).as_uri() + "?mode=rw", uri=True, timeout=30)) as current:
            if name == "Exposure.sqlite":
                queries = [f"SELECT * FROM {table}" for table in ("exposure", "frozen", "refused")]
            else:
                queries = ["SELECT * FROM events WHERE id=" + str(kept.execute("SELECT COALESCE(MAX(id),0) FROM events").fetchone()[0])]
            if any(set(kept.execute(query)) - set(current.execute(query)) for query in queries):
                return f"{name} lacks recorded history"
    except sqlite3.DatabaseError as error:
        return f"{name} is unreadable: {error}"
    return None


INPUTS = ("Parts", "Intake", "Registry")


def check_layout(workspace, files):
    settings = json.loads(files[workspace / "Installation/Guard/SupervisorConfig.json"])
    intake = json.loads(files[Path(settings["gap_progress"]["config"])])["intake"]
    repair = json.loads(files[Path(settings["gap_repairs"]["config"])])
    registry = json.loads(files[Path(repair["registry_config"])])
    paths = (intake["folder"], intake["state"], registry["output"])
    if any(Path(path) != workspace / name for name, path in zip(INPUTS, paths)):
        raise Blocked("restart data must use the synthetic Parts, Intake and Registry directories")


def input_files(workspace):
    files = {}
    for name in INPUTS:
        root = workspace / name
        if not os.path.lexists(root):
            continue
        canonical_path(root)
        for directory, folders, names in root.walk(on_error=raise_walk_error):
            for child in folders + names:
                path = directory / child
                if path.is_symlink() or path.is_junction():
                    raise RuntimeLoss(f"redirected restart data: {path}")
            for child in names:
                path = directory / child
                if name == "Parts" and (path.suffix.lower() != ".sldprt" or child.startswith("~$")):
                    continue
                if name == "Intake" and (child.startswith("Intake.sqlite3") or
                                         any(part.endswith((".new", ".partial")) for part in path.relative_to(root).parts)):
                    continue
                if child.startswith(".pointer-") or child.endswith((".tmp", ".lock", ".partial")):
                    continue
                key = "Inputs/" + path.relative_to(workspace).as_posix()
                files[key] = file_pin(path)
    return files


def raise_walk_error(error):
    raise error


def retired_record(key, sha, current):
    parts = key.split("/")
    if len(parts) != 5 or parts[:2] != ["Inputs", "Registry"]:
        return False
    if parts[2] == "Captures":
        recipe, filename = parts[3:]
    elif parts[2] == "Results":
        recipe, filename = Path(parts[4]).stem, "result-" + parts[3] + ".json"
    else:
        return False
    prefix = f"Inputs/Registry/Captures/{recipe}/Retired/"
    matches = [value for other, value in current.items() if other.startswith(prefix) and other.endswith("/" + filename)]
    if matches and sha not in matches:
        raise RuntimeLoss(f"cannot reconcile retired history for {key}")
    return bool(matches)


def input_losses(rows, current):
    lost = []
    pointer = "Inputs/Intake/Current.json"
    changed = pointer in current and current[pointer] != rows.get(pointer)
    for key, sha in rows.items():
        if not key.startswith("Inputs/") or key in current:
            continue
        if key == "Inputs/Intake/Failure.json" and pointer in current:
            continue
        if changed and (key.startswith(("Inputs/Intake/Batches/", "Inputs/Intake/Parts/"))
                        or key.startswith("Inputs/Intake/Reads-") and "/Parts/" in key):
            continue
        if not retired_record(key, sha, current):
            lost.append(key)
    return lost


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
        self.journal = {}
        self.token = uuid.uuid4().hex
        self.restored, self.budget_closed = set(), False

    @contextmanager
    def owner(self):
        with promote.custody(self.workspace):
            self.journal = load(self.journal_path, {})
            self.policy_path = self.journal_path.with_name("FailurePolicy.json")
            self.policy = load(self.policy_path, {})
            if self.policy_path.exists():
                self.validate_policy()
            elif self.journal.get("failure_policy"):
                raise Blocked("deployment failure policy is missing")
            yield

    def validate_policy(self):
        policy = self.policy
        if (not isinstance(policy, dict) or policy.get("catalog") != self.catalog_pin
                or policy.get("mode") not in ("rollback", "fix-forward")
                or not isinstance(policy.get("failures"), dict) or "hold" not in policy):
            raise Blocked("invalid deployment failure policy")
        failures, held = policy["failures"], policy["hold"]
        if held is not None and (not isinstance(held, str) or held not in failures or policy["mode"] != "fix-forward"):
            raise Blocked("invalid fix-forward hold")
        for name, row in failures.items():
            if (name not in self.roster or not isinstance(row, dict) or not isinstance(row.get("fault"), str)
                    or not row["fault"] or not promote.hex_pin(row.get("active_sha256"))
                    or "previous" not in row or row["previous"] is not None and row["previous"] not in self.roster):
                raise Blocked("invalid failure evidence")
        if not set(self.journal.get("failed_generations", ())).issubset(failures):
            raise Blocked("failure policy lacks journaled failures")

    def choose_policy(self, mode, target, active_pin):
        if not self.policy and mode != "fix-forward":
            return
        if not self.policy:
            self.policy = dict(catalog=self.catalog_pin, mode=mode, hold=None, failures={})
        if target in self.policy["failures"]:
            raise Blocked("a failed generation cannot be redeployed")
        held = self.policy["hold"]
        if held is not None:
            if active_pin != self.policy["failures"][held]["active_sha256"]:
                raise Blocked("the active pointer differs from the held generation")
            if mode == "rollback" or target in {row["previous"] for row in self.policy["failures"].values()}:
                raise Blocked("a fix-forward hold requires a corrected generation")
        self.policy["mode"] = mode or self.policy["mode"]
        publish(self.policy_path, self.policy)

    def hold_failure(self, value, active_pin, fault):
        generation = value["active"]
        self.policy["failures"].setdefault(generation, dict(fault=fault, previous=value["previous_active"],
                                                           active_sha256=active_pin, observed=time.time()))
        self.policy["hold"] = generation
        try:
            publish(self.policy_path, self.policy)
            self.record("holding", generation=generation, fault=fault, trial=None, reverting=None)
        finally:
            self.stop()
        self.record("held")
        return dict(status="held", generation=generation, failed_generation=generation,
                    active_sha256=active_pin, fault=fault, failure_policy="fix-forward")

    def reclaim(self):
        """Remove only what an ended deployment of this journal left. custody() proves that its process has ended."""
        token = self.journal.get("owner")
        lock, history = self.workspace / ".CutoverLock", self.workspace / "History"
        held = os.path.lexists(lock)
        holder = promote.lock_owner(lock) if held else None
        if held and (token is None or holder != token):
            raise Blocked(f"the cutover lock belongs to {holder or 'an unknown promoter'}; reconcile that promoter first")
        own = (f".pointer-{token}-", f".cutover-{token}-")
        for path in history.glob(".pointer-*"):
            if token is None or not path.name.startswith(own):
                raise Blocked(f"{path.name} belongs to another promoter; reconcile that promoter first")
        if token is None:
            return
        if held:
            promote.release_lock(lock, token)
        for folder in (self.workspace, history):
            for leftover in list(folder.iterdir()):
                if leftover.name.startswith(own[0]):
                    leftover.unlink()
                elif leftover.name.startswith(own[1]):
                    (leftover / "Owner.json").unlink(missing_ok=True)
                    leftover.rmdir()

    def record(self, phase, **changes):
        if self.policy:
            self.journal["failure_policy"] = self.policy["mode"]
            self.journal["failed_generations"] = sorted(self.policy["failures"])
        self.journal.update(phase=phase, updated=time.time(), owner=self.token, **changes)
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
        result = promote.switch_pointer(argparse.Namespace(
            action=action, catalog_sha256=self.catalog_pin, target=target, expected_active=expected), self.workspace, self.token)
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
        rows = [self.installation / name for name in (STATUS, *DATABASES)]
        rows += [path for path in store.rglob("*") if path.is_file() and path.name != "ledger.sqlite3"
                 and not path.name.startswith((".", "ledger.sqlite3-")) and path.suffix not in (".lock", ".tmp", ".partial")]
        # A budget that is copied after the report holds every charge that the report counts.
        return sorted((path for path in rows if path.is_file()), key=lambda path: (path != self.installation / REPAIR_REPORT, path))

    @staticmethod
    def verified_backup(folder):
        try:
            if file_pin(folder / "Manifest.json") == folder.name:
                rows = {row["path"]: row["sha256"] for row in load(folder / "Manifest.json")["files"]}
                if all(file_pin(folder / path) == sha for path, sha in rows.items()):
                    return rows
        except (OSError, ValueError):
            pass
        return None

    def last_backup(self):
        """Return the newest runtime backup whose bytes still match its manifest, preferring the one that the journal names."""
        home = self.workspace / "RuntimeBackups"
        folders = sorted((p for p in home.iterdir() if promote.hex_pin(p.name)), key=lambda p: p.stat().st_mtime_ns, reverse=True) if home.is_dir() else []
        folders.sort(key=lambda p: p.name != self.journal.get("runtime_backup"))
        for folder in folders:
            rows = self.verified_backup(folder)
            if rows is not None:
                return folder, rows
        if folders:
            raise ValueError("no intact runtime backup remains")
        return None, {}

    def missing(self, folder, rows, root):
        """Return the durable files of the backup that are gone or, for stored objects, no longer match their name."""
        gone = []
        for path in rows:
            if path.startswith("Inputs/"):
                continue
            here = root / path
            if not here.is_file():
                if durable(path, rows, root):
                    gone.append(path)
            elif path.startswith("Store/objects/") and file_pin(here) != rows[path]:
                gone.append(path)
        return gone

    def losses(self, folder, rows, root):
        inputs = input_files(self.workspace) if root == self.installation else input_files(root / "Inputs")
        found = [f"{path} is missing" for path in input_losses(rows, inputs)]
        found += [f"{path} is missing or damaged" for path in self.missing(folder, rows, root)]
        found += [f"{name} is missing" for name in (STATUS, *DATABASES)
                  if self.journal.get("ran") and name not in rows and not (root / name).is_file()
                  and (name != LEDGER or (root / "Store/gap-attempts").is_dir())]
        found += [reason for name in DATABASES if name in rows and (root / name).is_file()
                  and (reason := database_loss(name, folder, root))]
        reason = budget_loss(folder, rows, root)
        return found + ([reason] if reason else [])

    def backup_runtime(self):
        """Keep the reviewed guard status, work ledger, call budget and exposure rows that no configuration backup holds."""
        home = self.workspace / "RuntimeBackups"
        home.mkdir(exist_ok=True)
        folder, earlier = self.last_backup()
        staging = home / (".staging-" + str(os.getpid()))
        try:
            for attempt in range(3):
                shutil.rmtree(staging, ignore_errors=True)
                try:
                    rows = []
                    for name in INPUTS:
                        if not (self.workspace / name).is_dir() and (name != "Intake" or self.journal.get("ran")):
                            raise RuntimeLoss(f"missing restart directory: {name}")
                    inputs = input_files(self.workspace)
                    for key, sha in sorted(inputs.items()):
                        target = staging / key
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(self.workspace / key.removeprefix("Inputs/"), target)
                        if file_pin(target) != sha:
                            raise FileNotFoundError(f"restart data changed while copying {key}")
                        rows.append({"path": key, "sha256": sha})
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
                    if inputs != input_files(self.workspace):
                        raise FileNotFoundError("restart data changed during backup")
                    break
                except FileNotFoundError:
                    if attempt == 2:
                        raise
            # The copy is checked, not the installation, so a loss during the copy cannot enter a backup.
            lost = self.losses(folder, earlier, staging)
            if lost:
                charged = reported_charges(staging)
                if charged > spent(read_budget(staging / BUDGET) or []):
                    self.journal["charge_floor"] = max(charged, self.journal.get("charge_floor", 0))
                    publish(self.journal_path, self.journal)
                raise RuntimeLoss("; ".join(lost[:5]))
            publish(staging / "Manifest.json", {"files": rows})
            manifest = file_pin(staging / "Manifest.json")
            target = home / manifest
            if self.verified_backup(target) is None:
                self.set_aside(target)
                promote.settle_rename(staging, target)
        finally:
            shutil.rmtree(staging, ignore_errors=True)
        os.utime(target)
        self.journal["runtime_backup"] = manifest
        publish(self.journal_path, self.journal)
        for old in sorted((p for p in home.iterdir() if promote.hex_pin(p.name)), key=lambda p: p.stat().st_mtime_ns)[:-KEPT_BACKUPS]:
            shutil.rmtree(old)

    def set_aside(self, path):
        if path.exists():
            promote.settle_rename(path, path.with_name(f".{path.name}.damaged-{time.time_ns()}"))

    def restore_inputs(self, folder, rows):
        current = input_files(self.workspace)
        missing = input_losses(rows, current)
        for name in INPUTS:
            root = self.workspace / name
            if not root.exists():
                if not any(k.startswith("Inputs/") for k in rows) and self.journal.get("ran"):
                    raise RuntimeLoss(f"no restart snapshot for missing {name}")
                root.mkdir()
        # Publish the pointer last so that interrupted recovery can still restore the complete batch.
        for key in sorted(missing, key=lambda k: k == "Inputs/Intake/Current.json"):
            relative = Path(key.removeprefix("Inputs/"))
            if relative.is_absolute() or relative.parts[0] not in INPUTS or ".." in relative.parts:
                raise RuntimeLoss(f"invalid backup path: {key}")
            target = self.workspace / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            canonical_path(target.parent)
            raw = (folder / key).read_bytes()
            if pin(raw) != rows[key]:
                raise RuntimeLoss(f"restart backup changed during restore: {key}")
            temporary = promote.durable_file(target.parent, raw)
            try:
                os.link(temporary, target)
            finally:
                temporary.unlink(missing_ok=True)
            self.restored.add(key)

    def restore_runtime(self, repairs):
        """Restore only what is missing. Records that survived can be newer than the backup, so they stay.

        A restored budget is closed, because later charges are unknown."""
        folder, rows = self.last_backup()
        lost = self.journal.get("store_lost") or not (self.installation / "Store").is_dir()
        if folder is None and (lost or not all((self.installation / name).is_file() for name in (STATUS, *DATABASES))):
            raise ValueError("the installation is incomplete and no runtime backup exists")
        kept = json.loads((folder / BUDGET).read_bytes()) if BUDGET in rows else []
        current = read_budget(self.installation / BUDGET)
        # Without a backup, nothing shows whether a missing budget was ever charged.
        floor = self.journal.get("charge_floor", 0)
        unknown = (lost or floor > 0 or budget_loss(folder, rows, self.installation) is not None or folder is None and current is None
                   or any(row["job"] == RESTORED and row["calls"] is None for row in current or ()))
        if lost and folder:
            # The first restored file creates the store again, so an interrupted restore must know that it is not complete.
            self.journal["store_lost"] = True
            publish(self.journal_path, self.journal)
        self.restore_inputs(folder, rows)
        gone = self.missing(folder, rows, self.installation)
        wanted = [path for path in rows if not path.startswith("Inputs/") and path != BUDGET and (path in gone or lost and not (self.installation / path).is_file())]
        for path in wanted:
            target = self.installation / path
            self.set_aside(target)
            if path in DATABASES:
                for suffix in ("-wal", "-shm", "-journal"):
                    self.set_aside(target.with_name(target.name + suffix))
            publish(target, (folder / path).read_bytes())
        self.restored.update(wanted)
        if unknown:
            budget = merged_budget(kept, current or [])
            limit = max(repairs["max_calls"], reported_charges(self.installation), floor)
            if spent(budget) < limit:
                budget.append({"job": RESTORED, "started": time.time(), "reserved": limit - spent(budget), "calls": None})
            if budget != current:
                here = self.installation / BUDGET
                if current is None and here.exists():
                    # A copy, because an interruption must not leave the installation without a budget file.
                    shutil.copyfile(here, here.with_name(f".{here.name}.damaged-{time.time_ns()}"))
                publish(here, budget)
            self.budget_closed = True
        if lost or floor:
            self.journal.pop("store_lost", None)
            self.journal.pop("charge_floor", None)
            publish(self.journal_path, self.journal)
        remaining = self.losses(folder, rows, self.installation)
        if remaining:
            raise RuntimeLoss("; ".join(remaining[:5]))

    def configuration(self, generation):
        stage = self.workspace / "generations" / generation / "stage"
        return {Path(row["original"]): promote.read_regular(canonical_path(stage / row["restored"]))
                for row in load(stage / "Inventory.json")["files"]}

    def restore_source(self, roles, revision):
        """Return a checkout that holds the verified files of every role. One revision has one checkout for all its roles."""
        root = self.workspace / "Checkouts" / revision
        if all(source_intact(root, revision, role) for role in roles):
            return root, False
        packs = {role: path for role in TREES if (path := self.workspace / "SourceBackups" / f"{role}-{revision}.pack").is_file()}
        for role in roles:
            if role not in packs:
                raise ValueError(f"no {role} source backup for {revision}")
        partial = root.with_name(revision + ".partial")
        shutil.rmtree(partial, ignore_errors=True)
        partial.mkdir(parents=True)
        git(partial, "init", "-q")
        # Paths outside the backup stay absent by design, so git must treat these packs as a partial copy.
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "backup"),
                           ("remote.backup.promisor", "true"), ("remote.backup.url", "unavailable"),
                           ("core.sparseCheckout", "true"), ("core.longpaths", "true"), ("gc.auto", "0")):
            git(partial, "config", key, value)
        (partial / ".git/shallow").write_text(revision + "\n", encoding="ascii", newline="\n")
        (partial / ".git/info/sparse-checkout").write_text("\n".join(["/" + path for path in (*IGNORES, *(TREES[role] for role in packs))] + ["!/" + LEFT_OUT]) + "\n", encoding="ascii", newline="\n")
        for pack in packs.values():
            git(partial, "index-pack", "--stdin", "--promisor=backup", data=pack.read_bytes())
        git(partial, "checkout", "-q", "--detach", revision)
        for role in roles:
            if not source_intact(partial, revision, role):
                raise ValueError(f"restored {role} source differs from {revision}")
        if root.exists():
            promote.settle_rename(root, root.with_name(f"{revision}.damaged-{time.time_ns()}"))
        promote.settle_rename(partial, root)
        return root, True

    def sources(self, settings, files):
        """Return the roles of each checkout below this workspace, and the reader that the configuration names."""
        reader = json.loads(files[Path(settings["gap_progress"]["config"])])["intake"]["reader"]
        checkouts = {settings["revision"]: ["supervisor"]}
        if Path(reader["root"]) == self.workspace / "Checkouts" / reader["revision"]:
            checkouts.setdefault(reader["revision"], []).append("reader")
        return checkouts, reader

    def install(self, generation):
        """Put the verified staged bytes back at their original paths without replacing newer evidence."""
        promote.verify_generation(self.workspace, generation, self.roster[generation], promote.load_inspector(self.workspace))
        files = self.configuration(generation)
        check_layout(self.workspace, files)
        config = self.guard / "SupervisorConfig.json"
        if config not in files or any(not path.is_relative_to(self.installation) or ".." in path.parts for path in files):
            raise ValueError("generation does not belong to this installation")
        settings = json.loads(files[config])
        repairs = json.loads(files[Path(settings["gap_repairs"]["config"])])
        self.restore_runtime(repairs)
        for folder in (self.output, self.installation / "Store"):
            folder.mkdir(parents=True, exist_ok=True)
        exposure = self.installation / "Exposure.sqlite"
        staged = self.workspace / "generations" / generation / "stage" / "exposure.sqlite"
        if not exposure.is_file():
            if self.journal.get("ran"):
                raise ValueError("the exposure history is missing and no runtime backup holds it")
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
        checkouts, reader = self.sources(settings, files)
        built = {revision: self.restore_source(roles, revision) for revision, roles in checkouts.items()}
        source, rebuilt = built[settings["revision"]]
        evidence = dict(restored=sorted(self.restored), budget_closed=self.budget_closed, source_rebuilt=rebuilt)
        if "reader" in checkouts.get(reader["revision"], ()):
            evidence["reader_rebuilt"] = built[reader["revision"]][1]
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

    def keep_runtime(self, passed=()):
        try:
            self.backup_runtime()
            return {}
        except passed:
            raise
        except FAILURES as error:
            return dict(runtime_backup_error=str(error) or type(error).__name__)

    def start(self, generation):
        source, settings, evidence = self.install(generation)
        self.record("starting", generation=generation, ran=True)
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
            if self.policy.get("hold") is not None:
                self.policy["hold"] = None
                publish(self.policy_path, self.policy)
            self.record("completed", generation=generation, fault=None, trial=None, reverting=None)
            return dict(status="deployed", generation=generation, active_sha256=active_pin, **evidence, **self.keep_runtime())
        if self.policy.get("mode") == "fix-forward":
            return self.hold_failure(value, active_pin, fault)
        if revertible and value["action"] == "cutover" and not self.operator_stop():
            return self.revert(generation, fault)
        self.stop()
        self.record("held", fault=fault)
        return dict(status="held", generation=generation, fault=fault, active_sha256=active_pin)

    def revert(self, failed, fault):
        """Return to the predecessor. The journal keeps the failure until that ends, so recovery continues here and not with the candidate."""
        # A candidate that was deployed from a hold has a failed generation as its predecessor.
        earlier = self.journal.get("reverting") or {}
        unfit = {*earlier.get("unfit", ()), earlier.get("generation")} - {None, failed}
        self.record("reverting", reverting=dict(generation=failed, fault=fault, unfit=sorted(unfit)))
        self.stop()
        value, active_pin = self.pointer()
        if self.operator_stop():
            self.record("held", fault=fault)
            return dict(status="held", generation=value["active"], failed_generation=failed, fault=fault, active_sha256=active_pin)
        moved = value["active"] != failed
        prior = value["active"] if moved else value["previous_active"]
        if prior in unfit:
            second = f"{prior} failed before, so no generation can run again"
            self.record("held", generation=failed, fault=fault, rollback_fault=second)
            return dict(status="held", generation=failed, failed_generation=failed, fault=fault, rollback_fault=second, active_sha256=active_pin)
        try:
            if not moved:
                self.switch("rollback", prior, active_pin)
            second, evidence = self.start(prior)
        except FAILURES as error:
            second, evidence = str(error) or type(error).__name__, {}
        if second is not None:
            self.stop()
        value, active_pin = self.pointer()
        result = dict(generation=value["active"], failed_generation=failed, fault=fault, active_sha256=active_pin)
        if second is None:
            self.record("rolled_back", generation=prior, fault=fault, trial=None, reverting=None)
            return dict(result, status="rolled_back", **evidence, **self.keep_runtime())
        self.record("held", generation=value["active"], fault=fault, rollback_fault=second)
        return dict(result, status="held", rollback_fault=second)

    def activate(self, target):
        """Stop, back up, move the pointer and start the target. The journal names the target before anything changes."""
        value, active_pin = self.pointer()
        # While the pointer still names a failed generation, its rollback stays open. Recovery must not start it.
        reverting = self.journal.get("reverting")
        if not value or not reverting or reverting["generation"] != value["active"]:
            reverting = None
        if value and not reverting and self.journal.get("phase") == "held":
            reverting = dict(generation=value["active"], fault=self.journal["fault"], unfit=[])
        self.record("stopping", generation=target, trial=target, reverting=reverting, rollback_fault=None)
        self.stop()
        self.backup_runtime()
        self.record("switching")
        try:
            self.switch("cutover" if value else "initialize", target, active_pin or "absent")
        except FAILURES as error:
            if self.pointer()[1] != active_pin:
                raise
            fault = str(error) or type(error).__name__
            if value is None:
                self.record("held", fault=fault)
                return dict(status="held", generation=None, fault=fault)
            if reverting or self.policy.get("hold") is not None:
                self.record("held", generation=value["active"], fault=fault, trial=None)
                return dict(status="held", generation=value["active"], failed_generation=target, fault=fault, active_sha256=active_pin)
            self.record("starting", generation=value["active"], fault=fault, trial=None)
            result = self.settle(False)
            return dict(result, status="rolled_back" if result["status"] == "deployed" else "held", failed_generation=target, fault=fault)
        self.record("installing")
        return self.settle(True)

    def require_complete(self):
        if not (self.installation / STATUS).is_file() or not (self.installation / "Store").is_dir():
            raise Blocked("the installation is incomplete; run recover first")

    def deploy(self, target, expected, mode=None):
        with self.owner():
            if self.journal and self.journal["phase"] not in SETTLED:
                raise Blocked(f"deployment interrupted while {self.journal['phase']}; run recover first")
            if self.operator_stop():
                raise Blocked("an operator stop marker is present")
            self.reclaim()
            value, active_pin = self.pointer()
            if (active_pin or "absent") != expected:
                raise Blocked("active generation differs from the expected pin")
            if target not in self.roster or value and value["active"] == target:
                raise Blocked("target is unknown or already active")
            check_layout(self.workspace, self.configuration(target))
            self.require_complete()
            try:
                folder, rows = self.last_backup()
                lost = self.losses(folder, rows, self.installation)
            except ValueError as error:
                raise Blocked(str(error)) from error
            if lost or value and folder is None:
                raise Blocked("runtime records or their backup are lost; run recover first: " + "; ".join(lost[:5]))
            self.choose_policy(mode, target, active_pin)
            return self.activate(target)

    def recover(self):
        """Safe to repeat. It returns at once when the active generation already runs."""
        with self.owner():
            if self.operator_stop():
                return dict(status="stopped", reason="an operator stop marker is present")
            self.reclaim()
            phase, trial, reverting = (self.journal.get(key) for key in ("phase", "trial", "reverting"))
            value, active_pin = self.pointer()
            if value is None:
                if phase not in ("stopping", "switching") or trial not in self.roster:
                    raise Blocked("no generation was ever activated")
                self.require_complete()
                result = self.activate(trial)
                return dict(result, status="recovered") if result["status"] == "deployed" else result
            # Without a journal, the active generation must count as one that ran and recorded exposures.
            self.journal.setdefault("ran", phase is None)
            generation = value["active"]
            failure = self.policy.get("failures", {}).get(generation)
            held = self.policy.get("hold")
            if held is not None and not failure and (
                    trial != generation or value["previous_active"] != held or value["action"] != "cutover"
                    or value["previous_sha256"] != self.policy["failures"][held]["active_sha256"]):
                raise Blocked("the pointer does not name a journaled correction")
            if failure:
                self.stop()
                if active_pin != failure["active_sha256"]:
                    raise Blocked("failed generation was selected outside deployment")
            files = self.configuration(generation)
            check_layout(self.workspace, files)
            settings = json.loads(files[self.guard / "SupervisorConfig.json"])
            if (phase in ("completed", "rolled_back") and not self.journal.get("charge_floor")
                    and locked(self.output / "Supervisor.sqlite3")
                    and not self.stop_marker.exists()
                    and all(path.is_file() and path.read_bytes() == raw for path, raw in files.items())
                    and all(source_intact(self.workspace / "Checkouts" / revision, revision, role)
                            for revision, roles in self.sources(settings, files)[0].items() for role in roles)):
                workers = self.serving(settings, time.time() - REPORT_SECONDS)
                if workers:
                    try:
                        kept = self.keep_runtime(RuntimeLoss)
                        # The supervisor repeats a held worker itself, so a restart would only lose its place.
                        return dict(status="healthy", generation=generation, active_sha256=active_pin,
                                    held_workers=[name for name, worker in workers.items() if worker.get("state") == "held"], **kept)
                    except RuntimeLoss:
                        pass
            self.record("recovering", generation=generation)
            self.stop()
            # Lost records are no fault of a candidate, so they are repaired before a failed start can move the pointer.
            self.restore_runtime(json.loads(files[Path(settings["gap_repairs"]["config"])]))
            if failure:
                return self.hold_failure(value, active_pin, failure["fault"])
            if reverting and generation == reverting["generation"] and self.policy.get("mode") == "fix-forward":
                return self.hold_failure(value, active_pin, reverting["fault"])
            if reverting and generation == reverting["generation"] and value["action"] != "cutover":
                self.record("held", generation=generation, fault=reverting["fault"], trial=None)
                return dict(status="held", generation=generation, fault=reverting["fault"], active_sha256=active_pin)
            if reverting and (value["active"] == reverting["generation"] and value["action"] == "cutover"
                              or value["action"] == "rollback" and value["previous_active"] == reverting["generation"]):
                return self.revert(reverting["generation"], reverting["fault"])
            result = self.settle(trial == generation)
            return dict(result, status="recovered") if result["status"] == "deployed" else result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("backup-source", "deploy", "recover"))
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--catalog-sha256")
    parser.add_argument("--target")
    parser.add_argument("--failure-policy", choices=("rollback", "fix-forward"),
                        help="deploy only, defaults to the saved policy or rollback")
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
        if args.failure_policy and args.action != "deploy":
            raise Blocked("--failure-policy is only valid for deploy")
        if args.action == "backup-source":
            if not promote.hex_pin(args.revision, 40):
                raise Blocked("a full revision is required")
            backup_source(args.repository.resolve(strict=True), args.revision, args.role, promote.rehearsal_workspace(args.workspace))
            result = dict(status="saved", role=args.role, revision=args.revision)
        else:
            work = Deployment(args.workspace, args.catalog_sha256, args.health_seconds, args.pause_at)
            result = work.deploy(args.target, args.expected_active, args.failure_policy) if args.action == "deploy" else work.recover()
    except (Blocked, promote.Owned) as error:
        result = dict(status="blocked", error=str(error))
    except FAILURES as error:
        result = dict(status="held", error=str(error) or type(error).__name__)
    print(json.dumps(result))
    return EXITS[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
