# SPDX-License-Identifier: MIT
"""Qualify every parametric registry recipe through one planned capture and binding learner."""
import argparse
import json
import itertools
import math
import os
import re
import sqlite3
import subprocess
import sys
import time
import traceback
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from threading import RLock
from dataclasses import fields, is_dataclass
from hashlib import file_digest, sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
ROLES = ("training_a", "training_b", "validation_a", "validation_b")
EXPERIMENT = re.compile("[0-9a-f]{64}")
RESERVED = re.compile("holdout|canary|v8|p05|revol", re.IGNORECASE)
ADMISSION = "no eligible progress-qualified successor cohort"


# ownership checks fail closed with the exact reason
def Require(condition, reason):
    if not condition:
        raise ValueError(reason)


# hashes give stable identities for plans batches and receipts
def Digest(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


# pinned inputs must not be redirected or edited under the owner
def Load(path, pin=None):
    Require(path.resolve(strict=True) == path.absolute(), "redirected input: " + path.name)
    raw = path.read_bytes()
    Require(pin is None or sha256(raw).hexdigest() == pin, "input changed: " + path.name)
    return json.loads(raw)


# evidence files are written once and never replaced
def WriteNew(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)


# progress files are replaced atomically while observers hold brief read locks
def Publish(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False), encoding="utf-8")
    for attempt in range(20):
        try:
            return os.replace(temporary, path)
        except PermissionError:
            time.sleep(0.5)
    os.replace(temporary, path)


# another process may hold a shared queue file for a moment
def ReadShared(path):
    for attempt in range(20):
        try:
            return path.read_bytes()
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(0.05)


# a checkout is trusted only at its pinned clean revision
def Clean(root, revision):
    head = subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"]).decode().strip()
    dirty = subprocess.check_output(["git", "-C", root, "status", "--porcelain", "--untracked-files=all"])
    Require(head == revision and not dirty, "checkout changed: " + str(root))


# the owner runs only while the main cohort guard is settled and idle
def Admitted(guard, raw):
    Require(not (guard / "Stop.json").exists(), "native capture stopped by the owner")
    Require((guard / "Status.json").read_bytes() == raw, "guard status changed")
    state = json.loads(raw)
    Require(state["status"] in ("settled", "failed") and not state["pending_capture_batches"]
            and state.get("reason") == ADMISSION and not state.get("adopted_supervisors"), "native owner boundary changed")
    for entry in state["cohorts"]:
        ledger = Path(entry["run"]) / "Store/ledger.sqlite3"
        with closing(sqlite3.connect(ledger.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            Require(not db.execute("select 1 from attempts where ended is null limit 1").fetchone(),
                    "controller still owns a live attempt")
    return state


# the scope binds the owner config guard host reader and capture checkout
def Scope(config, *, existing=False):
    settings = Load(config)
    guard_path = Path(settings["guard"]).resolve(strict=True)
    guard = Load(guard_path, settings["guard_sha256"])
    Require(guard.get("registry_qualification_capture_authorized") is True, "registry capture not authorized")
    output = Path(settings["output"])
    if not existing:
        output.mkdir(parents=True, exist_ok=True)
    raw = (guard_path.parent / "Status.json").read_bytes()
    scope = dict(settings=settings, config=config, config_raw=config.read_bytes(), guard_path=guard_path,
                 guard=guard, status_raw=raw, output=output.resolve(strict=True),
                 root=Path(guard["capture_root"]).resolve(strict=True), revision=guard["capture_revision"],
                 host=Load(Path(guard["host"]).resolve(strict=True), guard["host_sha256"]),
                 reader=Path(settings["reader"]).resolve(strict=True), budget=guard["registry_qualification_budget"])
    Require(scope["root"] == ROOT, "owner must run from the capture checkout")
    Check(scope)
    return scope


# every native step rechecks the whole admission boundary
def Check(scope):
    Require(scope["config"].read_bytes() == scope["config_raw"], "owner config changed")
    Load(scope["guard_path"], scope["settings"]["guard_sha256"])
    if scope.get("following"):
        Load(Path(scope["guard"]["host"]).resolve(strict=True), scope["guard"]["host_sha256"])
    Admitted(scope["guard_path"].parent, scope["status_raw"])
    Clean(scope["root"], scope["revision"])
    Clean(scope["reader"], scope["settings"]["reader_revision"])


# planned values stay near the known good default inside the declared domain
def Value(builder, name, seed, index, position):
    low, high = builder["domains"][name]
    default = builder["defaults"].get(name)
    if builder["units"].get(name) == "count":
        return int(low + (seed + index) % (int(high) - int(low) + 1))
    if type(default) in (int, float) and default > 0:
        low, high = max(low, default * 0.5), min(high, default * 1.5)
    fraction = 0.15 + 0.7 * ((0.37 + 0.618034 * (index + 1 + 5 * seed) + 0.41421 * position * (1 + seed // 16)) % 1)
    return round(low + (high - low) * fraction, 4)


# validation values must be unseen by training for every continuous control
def Separated(builder, cases):
    for name in builder["domains"]:
        unit = builder["units"][name]
        seen = [cases[role]["parameters"][name] for role in ROLES]
        if unit == "count":
            Require(len(set(seen)) >= 2, "count control does not vary")
        else:
            Require(len(set(seen)) == len(seen), "planned control values collide")


# every role must reach the native batch as a distinct configured case
def Distinct(plan):
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    if "error" in plan:
        return plan
    pins = [Digest(ValidateSolid(case)) for case in plan["cases"].values()]
    if len(set(pins)) != len(pins):
        return dict(recipe=plan["recipe"], error="control domain cannot supply distinct held out cases")
    return plan


# one frozen plan per recipe with four parametric roles or one structural role
def Plan(recipe, builder):
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    if not builder.get("domains"):
        case = dict(recipe=recipe, parameters={})
        try:
            ValidateSolid(case)
        except ValueError as exc:
            return dict(recipe=recipe, case=case, error=str(exc), traceback=traceback.format_exc())
        return dict(recipe=recipe, seed=None, kind="structure", cases=dict(structure=case))
    # a finite discrete domain smaller than the role set is captured exhaustively, one native case per legal value
    names = sorted(builder["domains"])
    if all(builder["units"].get(n) == "count" for n in names):
        grid = list(itertools.product(*[range(int(builder["domains"][n][0]), int(builder["domains"][n][1]) + 1) for n in names]))
        if 2 <= len(grid) < len(ROLES):
            cases = {"enumerated_" + str(i): dict(recipe=recipe, parameters=dict(zip(names, values))) for i, values in enumerate(grid)}
            try:
                for case in cases.values():
                    ValidateSolid(case)
            except ValueError as exc:
                return dict(recipe=recipe, cases=cases, error=str(exc), traceback=traceback.format_exc())
            return Distinct(dict(recipe=recipe, seed=None, kind="enumerated", cases=cases))
    reason, stack = "no admissible plan", None
    for seed in range(256):
        names = sorted(builder["domains"])
        # option controls a builder declares are planned on the same schedule as its driving parameters
        options = dict(domains=builder.get("option_domains", {}), defaults={}, units={})
        cases = {role: dict(recipe=recipe, parameters={n: Value(builder, n, seed, k, i) for i, n in enumerate(names)},
                            **({"options": {n: Value(options, n, seed, k, len(names) + i) for i, n in enumerate(sorted(options["domains"]))}}
                               if options["domains"] else {}))
                 for k, role in enumerate(ROLES)}
        try:
            Separated(builder, cases)
            for case in cases.values():
                ValidateSolid(case)
        except ValueError as exc:
            reason, stack = str(exc), traceback.format_exc()
            continue
        plan = Distinct(dict(recipe=recipe, seed=seed, kind="parametric", cases=cases))
        if "error" not in plan:
            return plan
        reason, stack = plan["error"], None
    return dict(recipe=recipe, cases=cases, error=reason, traceback=stack)


# runnable solidworks recipes from the registry with parametric ones first
def Recipes(selected, scope_structure):
    from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
    rows = []
    for recipe, builder in sorted(KRecipeBuilders.items()):
        if "solidworks" not in builder.get("applications", ("solidworks",)):
            continue
        if not builder.get("domains") and not scope_structure:
            continue
        if selected and recipe not in selected:
            continue
        rows.append((recipe, builder))
    return sorted(rows, key=lambda row: not row[1].get("domains"))


# plans are frozen once so retries never shift the evidence
def SelectedRecipes(scope):
    from RepairTickets import Read

    selected = scope["settings"].get("recipes")
    if not selected:
        return selected
    ready = Read(scope["output"] / "Repairs" / "Ready.json", {})
    return set(selected) | {recipe for row in ready.get("repairs", {}).values()
                            if row.get("kind") == "coverage"
                            and Contains(scope["root"], row["commit"], scope["revision"])
                            for recipe in row["recipes"]}


def Plans(scope):
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    plans = {}
    for recipe, builder in Recipes(SelectedRecipes(scope), scope["settings"].get("structure", False)):
        path = scope["output"] / "Plans" / (recipe + ".json")
        try:
            if not path.exists():
                WriteNew(path, Plan(recipe, builder))
            elif builder.get("domains") and Load(path).get("kind") == "structure":
                previous = Load(path)
                Require(previous["recipe"] == recipe and set(previous["cases"]) == {"structure"},
                        "unexpected frozen structure plan")
                candidate = Plan(recipe, builder)
                Require("error" not in candidate, candidate.get("error", "invalid control plan"))
                Require(candidate["kind"] == "parametric" and previous["cases"].keys().isdisjoint(candidate["cases"]),
                        "replacement controls overlap a frozen role")
                archived = path.parent / "Structure" / path.name
                if not archived.exists():
                    WriteNew(archived, previous)
                Require(Load(archived) == previous, "archived structure plan differs")
                Publish(path, candidate)
            elif "error" in Distinct(Load(path)):
                Publish(path, Plan(recipe, builder))
            plan = Distinct(Load(path))
            if "error" not in plan:
                for case in plan["cases"].values():
                    Require(ValidateSolid(case)["recipe"] == recipe, "frozen case belongs to another recipe")
            plans[recipe] = plan
        except Exception as exc:
            plans[recipe] = dict(recipe=recipe, error=str(exc), traceback=traceback.format_exc())
    return plans


# the allowance ledger charges each role before native execution
def Ledger(scope):
    path = scope["guard_path"].parent / "ProgressCapture" / "RegistryQualification.sqlite3"
    path.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    db.execute("create table if not exists charge(recipe text, role text, request text, status text, "
               "charged real, primary key(recipe, role))")
    db.execute("create table if not exists retired(recipe text, role text, request text, status text, "
               "charged real, retired real)")
    db.execute("create table if not exists repair_retry(ticket text, recipe text, primary key(ticket,recipe))")
    db.execute("create table if not exists pending_receipt(recipe text, role text, request text, charged real, "
               "digest text, outcome text, primary key(recipe,role))")
    db.execute("create table if not exists void(recipe text, role text, request text, batch text, reason text, "
               "voided real)")
    db.execute("create table if not exists void_released(recipe text, role text, request text, batch text, "
               "reason text, voided real, released real)")
    return db


def NativeAlive():
    listing = subprocess.run(["tasklist", "/FI", "IMAGENAME eq SLDWORKS.exe", "/NH", "/FO", "CSV"],
                             capture_output=True, text=True, check=True).stdout
    return "SLDWORKS.exe" in listing


# a charge whose native process is gone has no receipt to wait for, so it is voided and recaptured once
def Void(db, scope, rows, batch, reason):
    if not rows or NativeAlive():
        return False
    at = time.time()
    with db:
        db.execute("begin immediate")
        for recipe, role, request in rows:
            db.execute("insert into void values(?,?,?,?,?,?)", (recipe, role, request, batch, reason, at))
            db.execute("delete from charge where recipe=? and role=? and status='charged'", (recipe, role))
    WriteNew(scope["output"] / "Voids" / (str(time.time_ns()) + ".json"),
             dict(batch=batch, reason=reason, voided=at, revision=scope["revision"],
                  rows=[dict(recipe=r, role=k, request=q) for r, k, q in rows]))
    return True


# the capture tool tree fingerprints which builders and verifiers produced a receipt
def Tools():
    return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD:re/automation/CaptureTools"],
                                   text=True).strip()


def Contains(root, revision, pin):
    if not isinstance(revision, str) or len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        return False
    return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", revision, pin],
                          capture_output=True).returncode == 0


def RepairRetries(db, scope):
    from RepairTickets import Read

    repairs = scope["output"] / "Repairs"
    eligible = {}
    ready = Read(repairs / "Ready.json", {})
    accepted = Read(repairs / "Accepted.json", {})
    records = {**accepted, **ready.get("repairs", {})}
    ancestry = {}
    def contains(root, revision, pin):
        key = root, revision, pin
        if key not in ancestry:
            ancestry[key] = Contains(root, revision, pin)
        return ancestry[key]

    for ticket, row in records.items():
        reader_sha = row.get("reader_sha")
        if reader_sha and ticket not in ready.get("repairs", {}):
            continue
        owner_sha = row.get("owner_commit") if reader_sha else row["commit"]
        if not contains(scope["root"], owner_sha, scope["revision"]):
            continue
        if row.get("reader_changed") and not contains(
            scope["reader"], reader_sha or row["commit"], scope["settings"]["reader_revision"]
        ):
            continue
        for recipe in row["recipes"]:
            if not db.execute("select 1 from repair_retry where ticket=? and recipe=?", (ticket, recipe)).fetchone():
                eligible.setdefault(recipe, []).append(ticket)
    return eligible


# A tool tree change alone cannot release a request that has already failed twice.
def Retire(db, scope, plans=None):
    repairs = RepairRetries(db, scope)
    rejected = {r for (r,) in db.execute("select recipe from charge where status='rejected'")}
    repeated = {r for (r,) in db.execute(
        "select distinct c.recipe from charge c join retired h using(recipe, role, request) "
        "where c.status='rejected' and h.status='rejected'"
    )}
    retry = set()
    outstanding = {r for (r,) in db.execute("select distinct recipe from charge where status='charged'")}
    for recipe in sorted((rejected | repairs.keys()) - outstanding):
        if recipe in scope["preflight_held"] or plans is not None and recipe not in plans:
            continue
        if recipe in repeated and recipe not in repairs:
            continue
        folder = scope["output"] / "Captures" / recipe
        receipts = sorted(folder.glob("*.json"))
        tickets = sorted(repairs.get(recipe, ()))
        if not tickets and all(Load(p).get("capture_tools") == scope["tools"]
                               for p in receipts if "native_rejection" in Load(p)):
            continue
        retired = folder / "Retired" / (("repair-" + Digest(tickets)[:24]) if tickets else str(time.time_ns()))
        retired.mkdir(parents=True, exist_ok=True)
        for path in receipts:
            os.replace(path, retired / path.name)
        for path in sorted((scope["output"] / "Results").glob("*/" + recipe + ".json")):
            os.replace(path, retired / ("result-" + path.parent.name + ".json"))
        with db:
            db.execute("insert into retired select *, ? from charge where recipe=?", (time.time(), recipe))
            db.execute("delete from charge where recipe=?", (recipe,))
            db.executemany("insert into repair_retry values(?,?)", [(ticket, recipe) for ticket in tickets])
            # Voids from before a repair cannot hold the repaired recipe, or no accepted repair would ever be captured.
            if tickets:
                db.execute("insert into void_released select *, ? from void where recipe=?", (time.time(), recipe))
                db.execute("delete from void where recipe=?", (recipe,))
        retry.add(recipe)
    return retry


# charged roles without a receipt are voided once the native process is gone; a role voided twice holds
def Orphans(db, scope):
    rows = [row for row in db.execute("select recipe, role, request from charge where status='charged'").fetchall()
            if not (scope["output"] / "Captures" / row[0] / (row[1] + ".json")).exists()]
    Void(db, scope, rows, None, "charged role with no report after the owner stopped")
    held = {}
    for (recipe,) in db.execute("select recipe from void group by recipe, role having count(*) >= 2").fetchall():
        held[recipe] = "native capture was voided twice for the same role"
    for recipe, role in db.execute("select recipe, role from charge where status='charged'").fetchall():
        held.setdefault(recipe, "unsettled charge holds for owner recovery: " + role)
    return held


# the next batch fills whole recipes while the allowance lasts
def Next(db, scope, plans, held):
    charged = {(r, k) for r, k in db.execute("select recipe, role from charge").fetchall()}
    remaining = scope["budget"] - len(charged)
    batch = []
    for recipe, plan in plans.items():
        if "error" in plan or recipe in held or recipe in scope["preflight_held"]:
            continue
        roles = [role for role in plan["cases"] if (recipe, role) not in charged]
        if roles and len(batch) + len(roles) <= min(remaining, scope["settings"]["batch"]):
            batch += [(recipe, role, plan["cases"][role]) for role in roles]
    return batch


# requests are read again before every batch so a withdrawn one starts nothing more
def Experiments(scope, identities=None):
    from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    from Records import digest
    settings = scope["settings"].get("experiments")
    if settings is None:
        return {}
    Require(isinstance(settings, dict) and set(settings) == {"queue", "budget"} and isinstance(settings["queue"], str)
            and Path(settings["queue"]).is_absolute() and type(settings["budget"]) is int and settings["budget"] > 0,
            "invalid experiment settings")
    requests = {}
    folder = Path(settings["queue"]) / "Requests"
    paths = folder.glob("*.json") if identities is None else (folder / (name + ".json") for name in identities)
    for path in sorted(paths):
        if not EXPERIMENT.fullmatch(path.stem):
            continue
        cases = {}
        try:
            request = json.loads(ReadShared(path))
            Require(request["id"] == path.stem == digest({k: v for k, v in request.items() if k != "id"}),
                    "request differs from its identity")
            Require(request["schema_version"] == 1 and request["kind"] == "gap-experiment"
                    and request["capture_authorized"] is False, "unknown request form")
            Require(request["capture_tools"] == scope["tools"], "request was compiled with other capture tools")
            for row in request["experiments"]:
                recipe = row["recipe"]
                Require("solidworks" in KRecipeBuilders[recipe].get("applications", ("solidworks",)),
                        "recipe is not a SOLIDWORKS recipe: " + recipe)
                Require(not RESERVED.search(recipe), "recipe is reserved: " + recipe)
                Require(recipe not in scope["preflight_held"], scope["preflight_held"].get(recipe, ""))
                for part in ("training", "reserved"):
                    case = row[part]["case"]
                    Require(case["recipe"] == recipe and Digest(ValidateSolid(case)) == row[part]["case_sha256"],
                            "case differs from its compiled hash: " + recipe)
                    Require(recipe + "-" + part not in cases, "request repeats a recipe: " + recipe)
                    cases[recipe + "-" + part] = case
            Require(cases and len(cases) == request["planned_captures"], "request plans another number of captures")
            Require(len({Digest(ValidateSolid(case)) for case in cases.values()}) == len(cases), "request repeats a case")
        except (FileNotFoundError, PermissionError):
            # A withdrawn or held file starts nothing now. The next round reads it again.
            continue
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            requests[path.stem] = dict(cases={}, error=type(exc).__name__ + ": " + str(exc))
            continue
        requests[path.stem] = dict(cases=cases)
    return requests


def Label(name):
    return "experiment-" + name[:24]


# the full queued identity, not its short ledger label, must still ask for each case
def UnwantedExperiments(scope, batch, selected):
    labels = {name for name, _, _ in batch if name.startswith("experiment-")}
    if not labels:
        return set()
    identities = {label: [name for name in selected if Label(name) == label] for label in labels}
    current = Experiments(scope, [names[0] for names in identities.values() if len(names) == 1])
    asked = {label: current.get(names[0], {}).get("cases", {})
             for label, names in identities.items() if len(names) == 1}
    return {name for name, role, case in batch if name in labels and asked.get(name, {}).get(role) != case}


# requests spend their own budget inside the registry allowance and never start when they cannot finish
def NextExperiments(db, scope, requests, held):
    charged = {(r, k) for r, k in db.execute("select recipe, role from charge").fetchall()}
    if not requests:
        return []
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    spent = sum(r.startswith("experiment-") for r, _ in charged)
    remaining = min(scope["budget"] - len(charged), scope["settings"]["experiments"]["budget"] - spent)
    batch, pins = [], set()
    for name, request in requests.items():
        rows = [(Label(name), role, case) for role, case in request["cases"].items() if (Label(name), role) not in charged]
        if not rows or Label(name) in held:
            continue
        holds = sorted({case["recipe"] for case in request["cases"].values()} & held.keys())
        if holds:
            request["waiting"] = "the registry holds " + ", ".join(holds)
            continue
        if len(rows) > remaining:
            request["waiting"] = f"the experiment needs {len(rows)} captures and {max(remaining, 0)} are left"
            continue
        remaining -= len(rows)
        for row in rows:
            pin = Digest(ValidateSolid(row[2]))
            if pin not in pins and len(batch) < scope["settings"]["batch"]:
                pins.add(pin)
                batch.append(row)
    return batch


# the report names outcomes and hashes only so no reader of it learns a reserved result
def ReportExperiments(scope, requests, held):
    for name, request in requests.items():
        roles = {}
        for role, case in request["cases"].items():
            path = scope["output"] / "Captures" / Label(name) / (role + ".json")
            if path.exists():
                from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
                raw = path.read_bytes()
                roles[role] = dict(case_sha256=Digest(ValidateSolid(case)), receipt_sha256=sha256(raw).hexdigest(),
                                   outcome="rejected" if "native_rejection" in json.loads(raw) else "reported")
        rejected = sorted(role for role, row in roles.items() if row["outcome"] == "rejected")
        if "error" in request:
            state, reason = "refused", request["error"]
        elif rejected:
            state, reason = "rejected", "native capture rejected " + ", ".join(rejected)
        elif len(roles) == len(request["cases"]):
            state, reason = "captured", "every case has a receipt"
        elif Label(name) in held:
            state, reason = "held", held[Label(name)]
        else:
            state, reason = "pending", request.get("waiting", "waiting for a capture batch")
        PublishExperiment(scope, name, state, reason, roles=roles)


def PublishExperiment(scope, name, state, reason, **facts):
    report = dict(request=name, state=state, reason=reason, revision=scope["revision"],
                  capture_tools=scope["tools"], native_acceptance="not_established", **facts)
    path = scope["output"] / "Experiments" / (name + ".json")
    path.parent.mkdir(exist_ok=True)
    try:
        if not path.exists() or json.loads(ReadShared(path)) != report:
            Publish(path, report)
    except PermissionError as exc:
        # The next round or owner start publishes it again.
        print(f"Experiment report delayed: {exc}", file=sys.stderr, flush=True)


# no batch runs here, so the ledger holds every capture that a withdrawn request will ever use
def ReportWithdrawn(db, scope, requests):
    settings = scope["settings"].get("experiments")
    if settings is None:
        return
    queue = Path(settings["queue"])
    for path in sorted((queue / "Stale").glob("*.json")):
        if not EXPERIMENT.fullmatch(path.stem) or path.stem in requests or (queue / "Requests" / path.name).exists():
            continue
        charged, = db.execute("select count(*) from charge where recipe=?", (Label(path.stem),)).fetchone()
        PublishExperiment(scope, path.stem, "withdrawn", "the queue withdrew this request", roles={}, charged=charged)


def AwaitCapacity(scope, batch, stop):
    if "desktop_workers" not in scope["host"]:
        return True
    from CaptureTools.Catalogue.SolidWorks.CatalogueOracle import WaitSeconds
    from CaptureTools.Catalogue.SolidWorks.DesktopCatalogue import InitialRequirements, ReopenCount
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    from EncoderRoundTrip.DesktopCapacity import memory_status
    largest = max(ReopenCount(ValidateSolid(case)) for _, _, case in batch)
    rss, commit = InitialRequirements(2, 1 + largest)
    deadline = time.monotonic() + WaitSeconds(scope["host"])
    while not stop.exists():
        memory = memory_status()
        if memory["available_physical_bytes"] >= rss and memory["available_commit_bytes"] >= commit:
            return True
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            Publish(scope["output"].parent.parent / "Alert.json",
                    dict(reason="desktop capacity unavailable before charge", headroom=memory,
                         required_physical_bytes=rss, required_commit_bytes=commit))
            raise SystemExit("desktop capacity unavailable before charge")
        time.sleep(min(5, remaining))
        if stop.exists():
            return False
        Admitted(scope["guard_path"].parent, scope["status_raw"])
    return False


# charges commit before the native process can observe the cases
def Charge(db, scope, batch):
    with db:
        db.execute("begin immediate")
        used = db.execute("select count(*) from charge").fetchone()[0]
        Require(used + len(batch) <= scope["budget"], "registry allowance exhausted")
        charged = time.time()
        for recipe, role, case in batch:
            db.execute("insert into charge values(?,?,?,?,?)", (recipe, role, Digest(case), "charged", charged))
            db.execute("delete from pending_receipt where recipe=? and role=?", (recipe, role))
        Publish(scope["output"] / "ScalarExposurePending.json",
                dict(owner=scope["revision"], pid=os.getpid(), generation=os.urandom(16).hex()))
    return charged


# the oracle has not launched, so only this batch's provisional charges can be released
def ReleaseUnlaunched(db, batch, charged):
    with db:
        db.execute("begin immediate")
        for recipe, role, case in batch:
            removed = db.execute("delete from charge where recipe=? and role=? and request=? and charged=? "
                                 "and status='charged' and not exists (select 1 from pending_receipt "
                                 "where recipe=? and role=?)", (recipe, role, Digest(case), charged, recipe, role))
            Require(removed.rowcount == 1, "unlaunched batch charge changed")


class ExperimentAdmissionHold(Exception):
    def __init__(self, missing):
        super().__init__("experiment request unavailable before native launch")
        self.missing = missing


def SettleReceipt(db, scope, recipe, role, request, charged, digest, outcome):
    path = scope["output"] / "Captures" / recipe / (role + ".json")
    try:
        report = Load(path, digest)
    except (OSError, ValueError):
        return False
    if outcome != ("rejected" if "native_rejection" in report else "reported"):
        return False
    with db:
        updated = db.execute("update charge set status=? where recipe=? and role=? and status='charged' "
                             "and request=? and charged=?", (outcome, recipe, role, request, charged))
        if updated.rowcount != 1:
            return False
        db.execute("delete from pending_receipt where recipe=? and role=?", (recipe, role))
    return True


def RecoverReceipts(db, scope):
    for row in db.execute("select p.* from pending_receipt p join charge c using(recipe,role,request,charged) "
                          "where c.status='charged'").fetchall():
        SettleReceipt(db, scope, *row)


def CommitReceipt(db, scope, recipe, role, case, report):
    path = scope["output"] / "Captures" / recipe / (role + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    Require(not path.exists(), "receipt already exists")
    raw = json.dumps(dict(report, capture_tools=scope["tools"]), indent=2, sort_keys=True,
                     allow_nan=False).replace("\n", os.linesep).encode()
    request = Digest(case)
    outcome = "rejected" if "native_rejection" in report else "reported"
    with db:
        db.execute("begin immediate")
        charge = db.execute("select charged from charge where recipe=? and role=? and request=? and status='charged'",
                            (recipe, role, request)).fetchone()
        Require(charge is not None, "missing receipt charge")
        row = (recipe, role, request, charge[0], sha256(raw).hexdigest(), outcome)
        db.execute("insert into pending_receipt values(?,?,?,?,?,?)", row)
    with path.open("xb") as stream:
        stream.write(raw)
    Require(SettleReceipt(db, scope, *row), "receipt does not match pending charge")


# one parallel native batch with per case receipts
def Capture(db, scope, batch, selected):
    from CaptureTools.Catalogue.SolidWorks.RunSolidBatch import RunSolidBatch
    from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
    pins = [Digest(ValidateSolid(case)) for _, _, case in batch]
    Require(len(set(pins)) == len(pins), "batch repeats a configured case")
    if (scope["output"] / "Stop.json").exists():
        return
    charged = Charge(db, scope, batch)
    folder = scope["output"] / "Batches" / Digest([[b[:2] for b in batch], scope["tools"], time.time()])[:16]
    folder.mkdir(parents=True, exist_ok=True)
    # the desktop oracle calls this while waiting and again under its mutex before launch
    def check_admission():
        if (scope["output"] / "Stop.json").exists() or (scope["guard_path"].parent / "Stop.json").exists():
            raise ExperimentAdmissionHold({name for name, _, _ in batch})
        Check(scope)
        if missing := UnwantedExperiments(scope, batch, selected):
            raise ExperimentAdmissionHold(missing)

    try:
        reports = RunSolidBatch([b[2] for b in batch], folder / "Native", scope["host"], Revision=scope["revision"],
                                WaitCheck=check_admission, RepairEvidence=True)
    except ExperimentAdmissionHold as exc:
        ReleaseUnlaunched(db, batch, charged)
        return dict.fromkeys(exc.missing, str(exc))
    except Exception as exc:
        from CaptureTools.Catalogue.SolidWorks.SolidRecovery import SolidRecovery, UNSAFE_NATIVE_EXIT
        stack = traceback.format_exc()
        if isinstance(exc, SolidRecovery) and exc.status == UNSAFE_NATIVE_EXIT:
            rows = [(recipe, role, Digest(case)) for recipe, role, case in batch]
            if not Void(db, scope, rows, str(folder), f"{type(exc).__name__}: {exc}"):
                raise
            scope["infrastructure_streak"] = scope.get("infrastructure_streak", 0) + 1
            if scope["infrastructure_streak"] >= 2:
                Publish(scope["output"].parent.parent / "Alert.json",
                        dict(reason="capture infrastructure failed in consecutive batches", batch=str(folder),
                             error=f"{type(exc).__name__}: {exc}"))
                raise SystemExit("capture infrastructure failed in consecutive batches")
            return
        Check(scope)
        reports = [dict(case=ValidateSolid(case), native_rejection=f"{type(exc).__name__}: {exc}",
                        rejection_stage="capture infrastructure", traceback=stack) for _, _, case in batch]
        scope["infrastructure_streak"] = scope.get("infrastructure_streak", 0) + 1
    else:
        scope["infrastructure_streak"] = 0
    Check(scope)
    for (recipe, role, case), report in zip(batch, reports, strict=True):
        Require(report["case"] == ValidateSolid(case), "native batch reordered cases")
        CommitReceipt(db, scope, recipe, role, case, report)
    # a systemic failure would reject every remaining recipe in seconds, so the owner stops for diagnosis instead
    if scope["infrastructure_streak"] >= 2:
        Publish(scope["output"].parent.parent / "Alert.json",
                dict(reason="capture infrastructure failed in consecutive batches", batch=str(folder), error=reports[0]["native_rejection"]))
        raise SystemExit("capture infrastructure failed in consecutive batches")


# reader scalars normalized to recipe units by owner and name
def Scalars(raw, typed=None, *, reading=None, references=None, reference_choices=()):
    from InferenceGrid.Authoring.Independent.TypedScalars import NormalizeScalar
    from convert import open_document
    document = open_document(raw, source_format="solidworks.sldprt", strict=True,
                             include_brep=False, include_tessellation=False)
    if reference_choices:
        references.update(ReferenceRows(document, reading, reference_choices))
    if typed is not None:
        try:
            from InferenceGrid.Authoring.Independent.TypedScalars import TypedScalars
            typed.extend(TypedScalars(document))
        except (ImportError, ValueError, AttributeError, TypeError):
            typed.clear()
    names = {step.id: step.name for step in document.feature_timeline}
    values = {}
    for p in document.parameters:
        if p.role.value != "driving" or type(p.value.value) not in (int, float):
            continue
        normalized = NormalizeScalar(p.value)
        if normalized is None:
            continue
        _, value = normalized
        key = names.get(p.owner_id, str(p.owner_id)) + "/" + p.name
        # SOLIDWORKS gives linked dimensions one shared name, so a repeated key is one value when every copy agrees
        Require(key not in values or Close(values[key], value), "duplicate reader scalar " + key)
        values[key] = value
    owners = {p.owner_id for p in document.parameters if p.role.value == "driving"}
    for step in document.feature_timeline:
        if step.id in owners or not is_dataclass(step.definition):
            continue
        for field in fields(step.definition):
            value = getattr(step.definition, field.name)
            parts = [getattr(value, a) for a in ("x", "y", "z")] if all(hasattr(value, a) for a in ("x", "y", "z")) else [value]
            if all(type(v) in (int, float) for v in parts) and len(set(parts)) == 1:
                values[step.name + "/definition." + field.name] = parts[0]
    return values


def MeasuredControls(fields, reading):
    values = {}
    for name, (_, field) in fields.items():
        if field == "face.distance" and "face_edit" in reading:
            values[name] = reading["face_edit"]["distance_m"] * 1000
        elif field == "face_chamfer.distance" and "chamfer" in reading:
            native = reading["chamfer"]
            faces = native["kind"] == "face-face" and len(native["face_set1"]) == len(native["face_set2"]) == 1
            edge = native["kind"] == "offset-face" and len(native["selected_edges_mm"]) == 1
            Require((faces or edge) and native["asymmetric"] is False and native["profile_type"] == 3,
                    "ambiguous face chamfer")
            values[name] = native["distance_m"] * 1000
        elif field == "surface.distance":
            blocks = [reading[k] for k in ("extend_surface", "offset_surface") if k in reading]
            Require(len(blocks) == 1, "ambiguous or missing surface distance owner")
            values[name] = blocks[0]["distance_m"] * 1000
        elif field == "surface.thickness" and "thicken_surface" in reading:
            values[name] = reading["thicken_surface"]["thickness_m"] * 1000
        elif field == "sheet.thickness" and "sheet" in reading:
            sheet = reading["sheet"]
            value = sheet["sheet_thickness_m"] * 1000
            Require(sheet["is_sheet_metal"] and Close(value, sheet["base_thickness_m"] * 1000),
                    "sheet and base thickness disagree")
            values[name] = value
        elif field in ("profile.width_mm", "profile.diameter_mm"):
            key = field.split(".")[1]
            blocks = [v for v in reading.values() if isinstance(v, dict) and key in v
                      and v.get(key.removesuffix("_mm") + "_driven_state") == 2]
            Require(len(blocks) <= 1, "ambiguous driving profile dimension")
            if blocks:
                values[name] = blocks[0][key]
            elif key == "width_mm" and "planar_boundaries" in reading:
                surface = reading["surface"]
                x, y, z, right, top, upper = surface["bounds_mm"]
                Require(surface["face_owner_equality"] == 1 and surface["face_count"] == 1
                        and surface["edge_count"] == 4 and z == upper and right > x and top > y
                        and Close(surface["area_mm2"], (right-x)*(top-y)), "unverified rectangular profile")
                values[name] = right-x
    Require(not values or values.keys() == fields.keys(), "incomplete native control measurements")
    Require(all(type(v) in (float, int) and math.isfinite(v) for v in values.values()), "invalid control reading")
    return values


# native bindings arrive keyed in recipe units, as listed driving dimensions in system units, or as face edit readback
def Truth(recipe, reading):
    from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
    bindings = reading.get("parameter_bindings")
    fields = KRecipeBuilders[recipe].get("native_fields", {})
    if bindings is None:
        return MeasuredControls(fields, reading)
    if isinstance(bindings, dict):
        from CaptureTools.Catalogue.SolidWorks.SketchControlMeasures import CheckControls
        values = {k: v["value"] for k, v in bindings.items()}
        CheckControls(recipe, reading, values)
        return values
    units = KRecipeBuilders[recipe]["units"]
    return {row["name"]: row["value"] if units[row["name"]] == "choice"
            else row["system_value"] * (180 / math.pi if units[row["name"]] == "deg" else 1000)
            for row in bindings if row.get("name") in units and (units[row["name"]] == "choice" or row.get("driven_state") == 2)}


def ReferenceRows(document, reading, choices):
    bindings = reading.get("parameter_bindings")
    if not isinstance(bindings, dict):
        return {}
    tree = reading.get("feature_tree", ())
    by_name = {}
    for feature in tree:
        by_name.setdefault(feature["name"], []).append(feature)
    timeline = document.FeatureTimeline
    by_id = {}
    native_ids = {}
    for feature in timeline:
        by_id.setdefault(feature.EntityId, []).append(feature)
        native_ids.setdefault(feature.Attributes.get("native_object_id"), []).append(feature)

    # Native readback and file metadata use different spellings for these feature types.
    aliases = {"ProfileFeature": "Sketch", "PlanarSurface": "Surface-Plane",
               "3DProfileFeature": "3D Sketch", "RefPlane": "Plane"}

    def feature_named(name):
        matches = by_name.get(name, ())
        Require(len(matches) == 1, "native feature name is missing or ambiguous: " + name)
        return matches[0]

    def identity(feature):
        return feature["type"], feature["name"]

    def decode(feature):
        native_type, name = identity(feature)
        matches = [step for step in timeline if step.EntityName == name
                   and step.Attributes.get("native_type") == aliases.get(native_type, native_type)]
        Require(len(matches) == 1, "decoded feature identity is missing or ambiguous: " + name)
        step = matches[0]
        native_id = step.Attributes.get("native_object_id")
        Require(type(native_id) is int and len(native_ids[native_id]) == len(by_id[step.EntityId]) == 1,
                "decoded native feature identity is missing or duplicated: " + name)
        return step

    def direct_parents(owner):
        parents = owner["parents"]
        Require(len(set(parents)) == len(parents), "duplicate native parent reference")
        inherited = {name for parent in parents for name in feature_named(parent)["parents"]}
        return tuple(identity(feature_named(name)) for name in parents if name not in inherited)

    rows = {}
    for name in choices:
        binding = bindings.get(name, {})
        owner_name = binding.get("owner")
        if not isinstance(owner_name, str) or owner_name not in by_name:
            continue
        try:
            owner = feature_named(owner_name)
            expected = direct_parents(owner)
        except (KeyError, ValueError):
            continue
        try:
            decoded = decode(owner)
            wanted = tuple(decode(feature_named(parent)).EntityId for _, parent in expected)
            actual = decoded.InputFeatureIds
            matches = len(set(actual)) == len(actual) and tuple(actual) == wanted
        except (KeyError, ValueError):
            matches = False
        rows[name] = (identity(owner), expected, matches)
    return rows


# binding rows pair native truth with reader scalars for each authored file
def CaptureOnly(report):
    case = report["case"]
    operation = case.get("options", {}).get("program", {}).get("operation", {})
    from CaptureTools.Catalogue.Recipes.FixedChamferRegistry import KChamferStudyPairs
    return case["recipe"] in KChamferStudyPairs or operation.get("capture_only") is True


def Rows(report, snapshot, *, include_variants=False, reference_choices=()):
    Require(not CaptureOnly(report), "capture-only study requires independent ownership evidence")
    rows = []
    reopened = report["measurements"]["observations"]["reopened_files"]
    variants = set()
    if include_variants:
        case = report["case"]
        prefix = case["recipe"] + "-solidworks-"
        variants = {prefix + variant["name"] + ".SLDPRT"
                    for variant in case["options"]["program"]["variants"]}
        Require(variants <= reopened.keys() and variants <= {a["file"] for a in report["archives"]},
                "structural result lacks a reopened variant archive")
    for archive in report["archives"]:
        name = archive["file"]
        if "-baseline-" not in name and "-edit-" not in name and name not in variants:
            continue
        raw = snapshot[id(report)][name]
        Require(sha256(raw).hexdigest() == archive["sha256"], "native archive changed")
        truth = Truth(report["case"]["recipe"], reopened[name])
        typed, references = [], {}
        values = Scalars(raw, typed, reading=reopened[name], references=references,
                         reference_choices=reference_choices)
        rows.append(dict(file=name, source=archive["sha256"], truth=truth, values=values,
                         typed=typed, references=references))
    Require(rows, "no authored files")
    return rows


# values agree to double precision after unit normalization
def Close(left, right):
    return math.isclose(left, right, rel_tol=1e-9, abs_tol=1e-7)


class NoScalarBinding(ValueError):
    pass


# a control binds only to the one scalar that tracks it in every training file
def Bind(rows, name):
    Require(len({r["truth"][name] for r in rows}) >= 2, "control does not vary in training")
    keys = [k for k in rows[0]["values"]
            if all(k in r["values"] and Close(r["values"][k], r["truth"][name]) for r in rows)]
    if not keys:
        raise NoScalarBinding("no reader scalar tracks the control")
    Require(len(keys) == 1, "ambiguous reader scalars " + ",".join(keys))
    return keys[0]


# held out captures must decode every bound control exactly
def Validate(rows, name, key):
    for row in rows:
        Require(key in row["values"], "bound scalar missing in validation " + row["file"])
        Require(Close(row["values"][key], row["truth"][name]), "validation mismatch " + row["file"])
    return len(rows)


def ReferenceField(training, validation, name):
    observations = [row["references"].get(name) for row in training]
    if not all(observations):
        return None
    owner = observations[0][0]
    targets = {}
    for row, (found_owner, parents, _) in zip(training, observations, strict=True):
        if found_owner != owner or not parents:
            return None
        choice = row["truth"][name]
        if targets.setdefault(choice, parents) != parents:
            return None
    if len(targets) < 2 or len(set(targets.values())) != len(targets):
        return None
    for row in training + validation:
        observed = row["references"].get(name)
        parents = targets.get(row["truth"][name])
        Require(parents is not None and observed == (owner, parents, True),
                "reader references differ from the native choice in " + row["file"])
    return dict(status="qualified", key="/".join((*owner, "parents")), kind="reference",
                training=len(training), validation=len(validation))


# per field learning keeps partial progress visible
def Field(training, validation, name, unit):
    try:
        try:
            key = Bind(training, name)
        except NoScalarBinding:
            reference = ReferenceField(training, validation, name) if unit == "choice" else None
            if reference is not None:
                return reference
            raise
        return dict(status="qualified", key=key, training=len(training), validation=Validate(validation, name, key))
    except (ValueError, KeyError) as exc:
        return dict(status="held", reason=str(exc), traceback=traceback.format_exc())


# a recipe qualifies when every native control binds and validates
def Selector(training, validation, name, unit):
    if unit not in ("", "mm", "deg", "ratio", "count"):
        return None
    columns = ("definition", "native_type", "operation", "parameter", "unit")
    def matches(row):
        grouped = {}
        for record in row["typed"]:
            key = tuple(record[k] for k in columns)
            grouped.setdefault(key, []).append(record["value"])
        return {key for key, values in grouped.items() if key[-1] == unit and len(values) == 1
                and Close(values[0], row["truth"][name])}
    eligible = set.intersection(*(matches(row) for row in training))
    if len(eligible) != 1:
        return None
    key, = eligible
    if validation and all(key in matches(row) for row in validation):
        return dict(zip(columns, key))


def Learn(scope, recipe, reports, snapshot, roles=ROLES):
    rejected = {role: r["native_rejection"] for role, r in reports.items() if "native_rejection" in r}
    if rejected:
        return dict(status="held", stage="capture", reason=sorted(set(map(str, rejected.values())))[0], roles=rejected)
    from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
    units = KRecipeBuilders[recipe]["units"]
    choices = tuple(name for name, unit in units.items() if unit == "choice")
    try:
        training_rows = {role: Rows(reports[role], snapshot, reference_choices=choices)
                         for role in roles[:len(roles) // 2]}
        training = [row for group in training_rows.values() for row in group]
        validation = [row for role in roles[len(roles) // 2:] for row in Rows(reports[role], snapshot, reference_choices=choices)]
    except (ValueError, KeyError, OSError) as exc:
        return dict(status="held", stage="read", reason=str(exc), traceback=traceback.format_exc())
    names = sorted(training[0]["truth"])
    if not names:
        return Structure(scope, recipe, reports, snapshot, roles)
    Require(validation and all(sorted(row["truth"]) == names for row in training + validation),
            "inconsistent control roster across native saves")
    Require({row["source"] for row in training}.isdisjoint(row["source"] for row in validation),
            "validation overlaps a training archive")
    fields = {name: Field(training, validation, name, units.get(name)) for name in names}
    measured = any("parameter_bindings" not in reading and "face_edit" not in reading
                   for report in reports.values()
                   for reading in report["measurements"]["observations"]["reopened_files"].values())
    if measured:
        for report in reports.values():
            expected = report["case"]["parameters"]
            for filename, reading in report["measurements"]["observations"]["reopened_files"].items():
                if "-baseline-" in filename:
                    actual = Truth(recipe, reading)
                    Require(all(k in expected and Close(actual[k], expected[k]) for k in names),
                            "reopened control differs from the planned baseline")
        structure = Structure(scope, recipe, reports, snapshot, roles)
        if structure["status"] != "read":
            if recipe == "sk-linear-pattern" and structure["status"] == "partial":
                structure["fields"].update(fields)
            return structure
    done = all(f["status"] == "qualified" for f in fields.values())
    if done:
        for name, result in fields.items():
            selector = Selector(training, validation, name, units.get(name))
            if selector:
                result["selector"] = selector
    contrast = {}
    if not done and set(training_rows) == set(ROLES[:2]):
        from InferenceGrid.Authoring.Independent.TrainingContrast import TrainingEvidence
        contrast = TrainingEvidence({role: reports[role] for role in training_rows}, training_rows, fields, snapshot)
    result = dict(status="qualified" if done else "partial", stage="learn", fields=fields,
                training_contrast=contrast,
                training_sources=sorted({row["source"] for row in training}),
                validation_sources=sorted({row["source"] for row in validation}),
                **({"structure": structure} if measured else {}))
    if recipe == "sk-linear-pattern":
        relation = fields["sketch.pattern_relation"] = LinearPatternRelation(reports.values(), snapshot)
        if relation["status"] != "read":
            result["status"] = "partial"
            if done:
                result["reason"] = relation["reason"]
    return result


# SOLIDWORKS packs mixed vectors, so each component carries its own unit and unit directions are not facts
LAYOUTS = {"plane_params_m": lambda block: ("dir",) * 3 + ("m",) * 3,
           "translation_m": lambda block: ("dir" if block.get("move_type") == 2 else "m",) * 3,
           "rotation": lambda block: ("m",) * 3 + ("rad",) * 3}


# native operation facts normalized to the reader length and angle units
def Facts(reopened):
    features = Owner(reopened.get("feature_tree") or [])
    Require(len(features) == 1, "native report has no single recipe feature")
    blocks = {"operation": features[0].get("operation") or {}}
    blocks.update({k: v for k, v in reopened.items() if isinstance(v, dict)
                   and k not in ("result_body", "open_status", "parameter_bindings")})
    facts = {}
    for block, values in blocks.items():
        for name, value in values.items():
            if name not in LAYOUTS and not name.endswith(("_m", "_rad")):
                continue
            unit = "m" if name.endswith("_m") else "rad"
            items = [(name, value, unit)] if type(value) in (int, float) and value != 0 else [
                (name + "[" + str(i) + "]", v, LAYOUTS[name](values)[i] if name in LAYOUTS else unit)
                for i, v in enumerate(value) if type(v) in (int, float) and v != 0
            ] if isinstance(value, list) else []
            for label, number, part in items:
                if part != "dir":
                    facts[block + "." + label] = number * 1000 if part == "m" else math.degrees(number)
    return facts


# reader sketch entities in sketch millimetres keyed by sketch name
def SketchDocument(raw):
    from convert import open_document
    return open_document(raw, source_format="solidworks.sldprt", strict=True,
                         include_brep=False, include_tessellation=False)


def ProjectionLinks(case, reading, document):
    operation = case.get("options", {}).get("program", {}).get("operation")
    if not isinstance(operation, dict) or (operation.get("owner"), operation.get("member")) != ("IModelDoc2", "InsertProjectedSketch2"):
        return {}
    from CaptureTools.Catalogue.SolidWorks.CheckFeatureInsert import CheckProjectedParents
    try:
        CheckProjectedParents(operation, reading)
        timeline = document.FeatureTimeline
        ids = {f.EntityId: f.EntityName for f in timeline}
        Require(len(ids) == len(timeline), "duplicate timeline identity")
        expected = {step["name"]: step["from"] if step["kind"] == "plane" else step["plane"]
                    for step in operation["setup"] if step["kind"] in ("plane", "polyline_sketch", "rectangle_sketch")}
        source, = [s["name"] for s in operation["selections"] if s["kind"] == "feature"]
        for name in sorted({*expected, *expected.values(), "SeedFeature", "RecipeFeature"}):
            Require(list(ids.values()).count(name) == 1, f"ambiguous or missing projection feature: {name}")
        results = {}
        for name in [*expected, "RecipeFeature"]:
            inputs = next(f.InputFeatureIds for f in timeline if f.EntityName == name)
            Require(all(i in ids for i in inputs), f"unresolved parent of {name}")
            actual = sorted(ids[i] for i in inputs)
            if name == "RecipeFeature":
                # The native inventory also lists the source sketch's support.
                # Verify that edge on the sketch whether or not the curve repeats it.
                allowed = [sorted([source, "SeedFeature"]), sorted(reading["inserted_feature"]["parents"])]
            else:
                allowed = [[expected[name]]]
            key = "graph.inputs." + name
            results[key] = (dict(status="read", keys=actual) if actual in allowed else
                            dict(status="held", reason=f"reader inputs {actual} differ from {allowed}"))
        return results
    except (ValueError, KeyError, TypeError) as exc:
        return {"graph.projection": dict(status="held", reason=str(exc))}


def SketchEntities(document):
    return {sketch.name: [e for e in sketch.entities if e.kind.value not in ("point", "native")] for sketch in document.sketches}


# a clamped b-spline evaluates by de Boor from its distinct knots and multiplicities
def Spline(geometry):
    knots = [k for k, m in zip(geometry.knots, geometry.multiplicities) for _ in range(m)]
    poles = [(v.x, v.y) for v in geometry.control_points]
    degree = geometry.degree
    def point(u, P=poles, p=degree, U=knots):
        span = max(i for i in range(p, len(P)) if U[i] <= u) if u < U[len(P)] else len(P) - 1
        d = [list(P[j]) for j in range(span - p, span + 1)]
        for r in range(1, p + 1):
            for j in range(p, r - 1, -1):
                a = (u - U[j + span - p]) / (U[j + 1 + span - r] - U[j + span - p])
                d[j] = [(1 - a) * d[j - 1][t] + a * d[j][t] for t in (0, 1)]
        return d[p]
    derivative = [tuple(degree * (poles[i + 1][t] - poles[i][t]) / (knots[i + degree + 1] - knots[i + 1]) for t in (0, 1)) for i in range(len(poles) - 1)]
    def speed(u):
        if degree == 1:
            return math.hypot(*derivative[max(i for i in range(len(derivative)) if knots[i + 1] <= u) if u < knots[-1] else -1])
        return math.hypot(*point(u, derivative, degree - 1, knots[1:-1]))
    nodes = [(-0.9602898564975363, 0.1012285362903763), (-0.7966664774136267, 0.2223810344533745), (-0.5255324099163290, 0.3137066458778873),
             (-0.1834346424956498, 0.3626837833783620), (0.1834346424956498, 0.3626837833783620), (0.5255324099163290, 0.3137066458778873),
             (0.7966664774136267, 0.2223810344533745), (0.9602898564975363, 0.1012285362903763)]
    length = 0.0
    for left, right in zip(geometry.knots, geometry.knots[1:]):
        for piece in range(16):
            a, b = left + (right - left) * piece / 16, left + (right - left) * (piece + 1) / 16
            length += sum(w * speed((a + b) / 2 + (b - a) / 2 * x) for x, w in nodes) * (b - a) / 2
    def distance(target):
        low, high = knots[0], knots[-1]
        best = min((low + (high - low) * i / 4000 for i in range(4001)), key=lambda u: math.dist(point(u), target))
        step = (high - low) / 4000
        for _ in range(60):
            left, right = max(low, best - step), min(high, best + step)
            best = min((left, (left + best) / 2, best, (best + right) / 2, right), key=lambda u: math.dist(point(u), target))
            step /= 2
        return math.dist(point(best), target)
    return point(knots[0]), point(knots[-1]), length, distance


# The portable arc uses a dimensionless parameter along the perpendicular axis.
def Parabola(native, entity):
    from CaptureTools.Catalogue.SolidWorks.CheckSketch import MatchParabolaLength
    if entity.kind.value != "arc_parabola" or entity.construction is not native.get("construction"):
        return False
    try:
        g = entity.geometry
        x, y = g.center.x, g.center.y
        ux, uy = g.axis.x, g.axis.y
        focal, first, last = g.focal_length, g.start_angle, g.end_angle
        points = [native[key] for key in ("apex_mm", "focus_mm", "start_mm", "end_mm")]
        length = native["length_mm"]
        if not all(math.isfinite(v) for v in (x, y, ux, uy, focal, first, last, length)):
            return False
        if focal <= 0 or first >= last or length <= 0 or abs(math.hypot(ux, uy) - 1) > 1e-7:
            return False
        if any(len(p) != 3 or not all(math.isfinite(v) for v in p) or abs(p[2]) > 1e-7 for p in points):
            return False
        apex, focus, start, end = [p[:2] for p in points]
        if math.dist((x, y), apex) > 1e-7 or math.dist((x + focal * ux, y + focal * uy), focus) > 1e-7:
            return False

        def point(t):
            along, across = focal * t * t, 2 * focal * t
            return x + along * ux - across * uy, y + along * uy + across * ux

        a, b = point(first), point(last)
        if min(max(math.dist(a, start), math.dist(b, end)),
               max(math.dist(a, end), math.dist(b, start))) > 1e-7:
            return False

        def primitive(t):
            return t * math.hypot(1, t) + math.asinh(t)

        measured = focal * (primitive(last) - primitive(first))
        return abs(measured - length) <= 1e-6 or MatchParabolaLength(native, dict(length_mm=measured))
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return False


# a native sketch entity reads when exactly one reader entity of its kind and construction carries its geometry
def Entity(native, decoded):
    def near(a, b):
        return all(abs(x - y) <= 1e-7 for x, y in zip(a, b))
    def same(entity):
        g = entity.geometry
        if native["kind"] == "parabola":
            return Parabola(native, entity)
        if native["kind"] == "ellipse" and entity.kind.value == "arc_ellipse":
            from InferenceGrid.Authoring.Independent.SketchEllipse import PartialEllipse
            return PartialEllipse(native, entity)
        if entity.kind.value != native["kind"] or entity.construction is not native["construction"]:
            return False
        if native["kind"] == "ellipse" and "start_mm" in native and "end_mm" in native:
            if not near(native["start_mm"], native["end_mm"]):
                return False
        if native["kind"] == "line":
            ends = [[g.start.x, g.start.y], [g.end.x, g.end.y]]
            want = [native["start_mm"][:2], native["end_mm"][:2]]
            return (near(ends[0], want[0]) and near(ends[1], want[1])) or (near(ends[0], want[1]) and near(ends[1], want[0]))
        if native["kind"] in ("arc", "circle"):
            if not (near([g.center.x, g.center.y], native["center_mm"][:2]) and abs(g.radius - native["radius_mm"]) <= 1e-7):
                return False
            if native["kind"] == "circle":
                return True
            # The reader orders the ends counterclockwise and can wrap through the atan2 seam.
            sweep = g.end_angle - g.start_angle
            if not 0 < abs(sweep) < math.tau or g.radius <= 0:
                return False
            sweep %= math.tau
            midpoint = native.get("midpoint_mm")
            length = native.get("length_mm")
            if not isinstance(midpoint, list) or len(midpoint) != 3 or type(length) not in (int, float):
                return False
            if not all(type(v) in (float, int) and math.isfinite(v) for v in midpoint) or not length > 0:
                return False
            angle = g.start_angle + sweep / 2
            point = [g.center.x + g.radius * math.cos(angle), g.center.y + g.radius * math.sin(angle), 0]
            if not near(point, midpoint) or not math.isclose(g.radius * sweep, length, rel_tol=0, abs_tol=1e-6):
                return False
            ends = [[g.center.x + g.radius * math.cos(a), g.center.y + g.radius * math.sin(a)] for a in (g.start_angle, g.end_angle)]
            want = [native["start_mm"][:2], native["end_mm"][:2]]
            return (near(ends[0], want[0]) and near(ends[1], want[1])) or (near(ends[0], want[1]) and near(ends[1], want[0]))
        if native["kind"] == "ellipse":
            center, major, minor = (native[k][:2] for k in ("center_mm", "major_mm", "minor_mm"))
            axis = [major[0] - center[0], major[1] - center[1]]
            cross = g.major_axis.x * axis[1] - g.major_axis.y * axis[0]
            return (near([g.center.x, g.center.y], center) and abs(g.major_radius - math.dist(center, major)) <= 1e-7
                    and abs(g.minor_radius - math.dist(center, minor)) <= 1e-7 and abs(cross) <= 1e-7)
        # a spline reads when its decoded curve keeps the native end points, passes every native fit point and matches the native length
        if native["kind"] == "spline":
            fits = [f[:2] for f in native["fit_points_mm"]]
            start, end, length, distance = Spline(g)
            return ((near(start, fits[0]) and near(end, fits[-1])) or (near(start, fits[-1]) and near(end, fits[0]))) \
                and abs(length - native["length_mm"]) <= 1e-6 and all(distance(f) <= 1e-6 for f in fits)
        return False
    return sum(map(same, decoded)) == 1


# spatial reader lines in millimetres, or None when a spatial sketch holds a curve the reader leaves undecoded
def SpatialLines(document):
    result = {}
    for sketch in document.sketches:
        native = [e for e in sketch.entities if e.kind.value == "native"]
        lines = [(e.construction, [[v * 1000 for v in end] for end in e.geometry.data["line_metres_3d"]])
                 for e in native if "line_metres_3d" in e.geometry.data]
        placed = [e for e in native if "line_metres_3d" in e.geometry.data or "point_metres_3d" in e.geometry.data
                  or e.geometry.entity_type in ("plane", "helper")]
        result[sketch.name] = lines if len(placed) == len(sketch.entities) else None
    return result


# a spatial native line takes one unused reader line with its construction state and both ends in model space
def TakeSpatialLine(native, lines):
    def near(a, b):
        return len(a) == len(b) == 3 and all(abs(x - y) <= 1e-7 for x, y in zip(a, b))
    want = native["start_mm"], native["end_mm"]
    for index, (construction, ends) in enumerate(lines):
        if construction is native["construction"] and (
                near(ends[0], want[0]) and near(ends[1], want[1]) or near(ends[0], want[1]) and near(ends[1], want[0])):
            del lines[index]
            return True
    return False


# every native sketch entity must decode once and the reader must invent no extra curves
def SketchFields(native, decoded, tree, spatial):
    fields = {}
    for sketch in native:
        name = sketch["name"]
        owners = [f.get("type") for f in tree if f.get("name") == name]
        frame = sketch.get("model_to_sketch_transform")
        legacy = "is_3d" not in sketch
        planar = owners == ["ProfileFeature"] and (legacy or sketch.get("is_3d") is False)
        if legacy or frame is not None:
            planar = planar and isinstance(frame, list) and len(frame) == 16 and all(
                type(v) in (float, int) and math.isfinite(v) for v in frame)
            if planar:
                axes = [frame[i:i + 3] for i in (0, 3, 6)]
                planar = frame[12] == 1 and all(
                    abs(math.sumprod(a, b) - int(i == j)) <= 1e-7
                    for i, a in enumerate(axes) for j, b in enumerate(axes))
        if legacy and any("kind" in entity for entity in sketch["entities"]):
            planar = False
        transform = frame if frame is not None else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
        got = decoded.get(name, [])
        lines = spatial.get(name)
        if (owners == ["3DProfileFeature"] and sketch.get("is_3d") is True and frame is None and lines is not None
                and sketch["entities"] and all(e.get("kind") == "line" for e in sketch["entities"])):
            left = list(lines)
            for index, entity in enumerate(sketch["entities"]):
                fields["sketch." + name + "." + str(index) + ".line"] = dict(status="read") if TakeSpatialLine(entity, left) else dict(
                    status="held", reason="reader does not decode the native spatial line")
            if len(lines) != len(sketch["entities"]):
                fields["sketch." + name + ".count"] = dict(status="held", reason="reader curve count %d differs from native %d" % (len(lines), len(sketch["entities"])))
            continue
        reason = "spatial or unclassified sketch cannot be verified with planar geometry"
        if not planar and not sketch["entities"]:
            fields["sketch." + name + ".dimension"] = dict(status="held", reason=reason)
        for index, entity in enumerate(sketch["entities"]):
            local = Local(entity, transform) if planar else None
            ok = local is not None and local["kind"] in ("line", "arc", "circle", "ellipse", "spline", "parabola") and Entity(local, got)
            fields["sketch." + name + "." + str(index) + "." + str(entity.get("kind") or entity.get("type"))] = dict(status="read") if ok else dict(
                status="held", reason="reader does not decode the native sketch entity" if planar else reason)
        if len(got) != len(sketch["entities"]):
            fields["sketch." + name + ".count"] = dict(status="held", reason="reader curve count %d differs from native %d" % (len(got), len(sketch["entities"])))
    return fields


# world observations map into sketch millimetres by the row vector convention p R + t that the native transform uses
def Local(entity, transform):
    if "kind" in entity:
        return entity if transform[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1] else None
    def place(point):
        local = [sum(point[j] * transform[3 * j + i] for j in range(3)) + transform[9 + i] * 1000 for i in range(3)]
        return local if abs(local[2]) <= 1e-7 else None
    if entity.get("type") == 0:
        ends = [place(entity["start_world_mm"]), place(entity["end_world_mm"])]
        return None if None in ends else dict(kind="line", construction=entity["construction"], start_mm=ends[0], end_mm=ends[1])
    if entity.get("type") == 1 and abs(entity["length_mm"] - 2 * math.pi * entity["radius_mm"]) <= 1e-6:
        center = place(entity["center_world_mm"])
        return None if center is None else dict(kind="circle", construction=entity["construction"], center_mm=center, radius_mm=entity["radius_mm"])
    return None


# principal datums are implicit native parents that the reader keeps as planes, not feature inputs
DATUMS = {"Front Plane", "Top Plane", "Right Plane", "Origin"}


# the recipe's own native feature is the named recipe feature, else its profile, else the newest feature
def Owner(tree):
    return [f for f in tree if f["name"] == "RecipeFeature"] or [f for f in tree if f["name"] == "RecipeProfile"] or tree[-1:]


# a parameterless recipe reads when the reader decodes the recipe feature once with the native parents in every authored file;
# a feature derived from the body, such as a centre of mass point, has no parents, so its decoded identity is the structure
def Graph(pairs, snapshot):
    from convert import open_document
    result = {}
    for report, row in pairs:
        native = Owner(report["measurements"]["observations"]["reopened_files"][row["file"]].get("feature_tree") or [])
        if len(native) != 1:
            return {}
        want = sorted(set(native[0]["parents"]) - DATUMS)
        raw = snapshot[id(report)][row["file"]]
        timeline = open_document(raw, source_format="solidworks.sldprt", strict=True,
                                 include_brep=False, include_tessellation=False).FeatureTimeline
        names = {f.EntityId: f.EntityName for f in timeline}
        byid = {f.EntityId: f for f in timeline}
        decoded = [f for f in timeline if f.EntityName == native[0]["name"]]
        # SOLIDWORKS lists a feature's consumed sketches together with each sketch's own parents
        inputs = [i for f in decoded[:1] for i in f.InputFeatureIds]
        inputs += [j for i in inputs if i in byid and byid[i].Attributes.get("native_type") == "Sketch" for j in byid[i].InputFeatureIds]
        parents = sorted(set(names[i] for i in inputs if i in names) - DATUMS) if len(decoded) == 1 else None
        if parents != want:
            return {"graph.parents": dict(status="held", reason="reader parents " + str(parents) + " differ from native " + str(want))}
        result = {"graph.parents": dict(status="read", keys=parents or [decoded[0].Attributes.get("native_type")])}
    return result


# Keep variant selection identical when reading the archive and comparing its measurements.
SKETCH_VARIANTS = (
    "sk-linear-pattern",
    "partial-ellipse", "partial-ellipse-major", "partial-ellipse-seam",
    "parabola", "parabola-focus-3", "parabola-focus-7",
    "sk-rectangle-circles-independent", "sk-rectangle-circles-lines", "sk-circular-pattern",
)


def PatternRelationHold():
    return dict(status="held", reason="pattern subtype and decoded operand bindings are unverified")


def LinearPatternRelation(reports, snapshot):
    count = 0
    try:
        for report in reports:
            for filename, reading in report["measurements"]["observations"]["reopened_files"].items():
                Require(filename in snapshot[id(report)], "no saved bytes to compare for " + filename)
                document = SketchDocument(snapshot[id(report)][filename])
                for native in reading["sketches"]:
                    sketch, = [s for s in document.sketches if s.name == native["name"]]
                    relations = [r for r in native["relations"] if r["type"] == 57]
                    decoded = [c for c in sketch.constraints if c.attributes.get("native_code") == 57]
                    Require(len(decoded) == len(relations) > 0,
                            f"reader carries {len(decoded)} of {len(relations)} native pattern relations in {filename}")
                    curves = {(tuple(e["id"]), e["type"]): Local(e, native["model_to_sketch_transform"]) for e in native["entities"]}
                    entities = {e.id: e for e in sketch.entities}
                    pending = list(decoded)
                    for relation in relations:
                        operands = [curves[tuple(e["id"]), e["segment_type"]] for e in relation["entities"]]
                        Require(len(operands) == 2 and all(o and o["kind"] == "circle" for o in operands),
                                "native pattern operands are not two sketch circles in " + filename)
                        matches = [c for c in pending if len(c.references) == 2
                                   and all(Entity(o, [entities[ref.entity_id]]) for o, ref in zip(operands, c.references))]
                        Require(len(matches) == 1, "decoded pattern operands differ from native operands in " + filename)
                        pattern = matches[0].attributes["native_pattern"]
                        Require(pattern["subtype"] == "linear", "decoded pattern is not linear in " + filename)
                        Require(len(pattern["direction"]) == 3 and all(len(o["center_mm"]) == 3 for o in operands),
                                "pattern direction or native centres are not three dimensional in " + filename)
                        shift = [b - a for a, b in zip(*(o["center_mm"] for o in operands))]
                        Require(all(abs(pattern["multiplier"] * pattern["step_mm"] * axis - moved) <= 1e-7
                                    for axis, moved in zip(pattern["direction"], shift)),
                                "decoded pattern step does not place the native instance in " + filename)
                        pending.remove(matches[0])
                    count += len(relations)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        return dict(status="held", reason=str(exc), traceback=traceback.format_exc())
    if not count:
        return PatternRelationHold()
    return dict(status="read", relations=count)


# the complete decoded relation list must equal the native one, so a pattern can be neither missed nor invented;
# a circular pattern also needs its count, and one step about its centre must carry its members onto each other
def PatternRelation(native, document):
    if not native or any("relations" not in sketch for sketch in native):
        return dict(status="held", reason="native report carries no sketch relation list")
    by_name = {sketch.name: sketch for sketch in document.sketches}
    patterns = 0
    for sketch in native:
        decoded = by_name.get(sketch["name"])
        if decoded is None or "native_relations" not in decoded.attributes:
            return dict(status="held", reason="reader publishes no complete relation inventory")
        entities = {e.id: e for e in decoded.entities}
        curves = {(int(e["kind"] != "line"), *e["id"]): e for e in sketch["entities"]}
        left = [(r["type"], [entities[i] for i in r["entity_ids"]]) for r in decoded.attributes["native_relations"]]
        circular = decoded.attributes["native_circular_patterns"]
        kinds = [p["type"] for p in circular]
        counts = []
        for relation in sketch["relations"]:
            operands = [curves.get((e.get("segment_type"), *e["id"])) for e in relation["entities"]]
            if None in operands:
                return dict(status="held", reason="native relation names an entity outside the measured curves")
            if relation["type"] in kinds:
                counts.append((relation["type"], operands))
                continue
            match = next((row for row in left if row[0] == relation["type"] and len(row[1]) == len(operands) and any(
                all(Entity(n, [e]) for n, e in zip(operands, order)) for order in (row[1], row[1][::-1]))), None)
            if match is None:
                return dict(status="held", reason="reader does not decode native relation type %d" % relation["type"])
            left.remove(match)
        if left or sorted(kind for kind, _ in counts) != sorted(kinds):
            return dict(status="held", reason="reader relations differ from the native inventory")
        if len(circular) > 1:
            return dict(status="held", reason="members of several circular patterns are unverified")
        for pattern in circular:
            pairs = [r for r in decoded.attributes["native_relations"] if len(r["entity_ids"]) == 2]
            # the native count relation names the seed and one of its copies
            seed = next((r["type"] for r in pairs if len(counts[0][1]) == 2 and any(
                all(Entity(n, [entities[i]]) for n, i in zip(counts[0][1], order)) for order in (r["entity_ids"], r["entity_ids"][::-1]))), None)
            if seed is None:
                return dict(status="held", reason="native pattern count names circles that the reader does not link")
            linked = [set(r["entity_ids"]) for r in pairs if r["type"] == seed]
            members = {i: entities[i].geometry for i in set().union(*linked)}
            if len(members) != pattern["count"] or any(entities[i].kind.value != "circle" for i in members):
                return dict(status="held", reason="reader pattern count differs from its linked circles")
            x, y = pattern["centre_mm"]
            c, s = math.cos(math.tau / pattern["count"]), math.sin(math.tau / pattern["count"])
            for g in members.values():
                dx, dy = g.center.x - x, g.center.y - y
                turned = x + c * dx - s * dy, y + s * dx + c * dy
                if sum(math.dist(turned, (h.center.x, h.center.y)) <= 1e-7 and abs(g.radius - h.radius) <= 1e-7 for h in members.values()) != 1:
                    return dict(status="held", reason="reader pattern centre does not carry its circles onto each other")
            patterns += 1
    return dict(status="read", patterns=patterns)


# a structural recipe reads when every native operation fact is decoded in every authored file
def Structure(scope, recipe, reports, snapshot, names=("structure",)):
    reports = [reports[name] for name in names]
    rejected = [r["native_rejection"] for r in reports if "native_rejection" in r]
    if rejected:
        return dict(status="held", stage="capture", reason=str(rejected[0]),
                    roles={name: report["native_rejection"] for name, report in zip(names, reports) if "native_rejection" in report})
    try:
        include_variants = recipe in SKETCH_VARIANTS
        pairs = [(report, row) for report in reports
                 for row in Rows(report, snapshot, include_variants=include_variants)]
        rows = [dict(row, facts=Facts(report["measurements"]["observations"]["reopened_files"][row["file"]])) for report, row in pairs]
    except (ValueError, KeyError, OSError) as exc:
        return dict(status="held", stage="read", reason=str(exc), traceback=traceback.format_exc())
    from PatternControls import NEGATIVE_CONTROLS
    expected_patterns = {"sk-circular-pattern": 1, **dict.fromkeys(NEGATIVE_CONTROLS, 0)}
    fields = {}
    for report, row in pairs:
        reading = report["measurements"]["observations"]["reopened_files"][row["file"]]
        raw = snapshot[id(report)][row["file"]]
        document = SketchDocument(raw)
        measured = SketchFields(reading.get("sketches") or [], SketchEntities(document), reading.get("feature_tree") or [], SpatialLines(document))
        measured.update(ProjectionLinks(report["case"], reading, document))
        if recipe in expected_patterns:
            relation = PatternRelation(reading.get("sketches") or [], document)
            if relation.pop("patterns", expected_patterns[recipe]) != expected_patterns[recipe]:
                relation = dict(status="held", reason="reader pattern inventory contradicts the recipe")
            measured["sketch.pattern_relation"] = relation
        for key, value in measured.items():
            if fields.get(key, dict(status="read"))["status"] == "read":
                fields[key] = value
    for name in sorted(rows[0]["facts"]):
        keys = [k for k in rows[0]["values"] if all(k in r["values"] and name in r["facts"]
                                                     and Close(r["values"][k], r["facts"][name]) for r in rows)]
        fields[name] = dict(status="read", keys=keys) if keys else dict(status="held", reason="no reader scalar carries the native fact")
    if recipe == "sk-linear-pattern":
        fields["sketch.pattern_relation"] = LinearPatternRelation(reports, snapshot)
    if not fields:
        fields = Graph(pairs, snapshot)
    if not fields:
        return dict(status="held", stage="structure", reason="native report exposes no numeric operation facts or sketches")
    done = all(f["status"] == "read" for f in fields.values())
    return dict(status="read" if done else "partial", stage="structure", facts=len(fields), files=len(rows), fields=fields)


# owner-side learning code and registry descriptors determine the result independently of capture builders
def ResultSources():
    folder = ROOT / "re/automation/CaptureTools/Catalogue/Recipes"
    paths = [folder.parent / "SolidWorks/CheckFeatureInsert.py", folder.parent / "SolidWorks/CheckSketch.py", ROOT / "re/automation/PatternControls.py", folder.parent / "SolidWorks/SketchControlMeasures.py", Path(__file__), Path(__file__).with_name("ScalarExposure.py"), Path(__file__).with_name("TrainingContrast.py"), Path(__file__).with_name("TypedScalars.py"), Path(__file__).with_name("SketchEllipse.py"), Path(__file__).with_name("ChamferCorrelation.py"), folder.parent / "SolidWorks/CheckFixedChamfer.py", folder / "RelationPins.py"] + sorted(folder.glob("*Registry.py"))
    return Digest([(str(p.relative_to(ROOT)), sha256(p.read_bytes()).hexdigest()) for p in paths])


def ReadResultInputs(scope, recipe, roles, snapshot=None):
    folder = scope["output"] / "Captures" / recipe
    inputs = []
    for role in roles:
        path = folder / (role + ".json")
        Require(path.resolve(strict=True) == path.absolute(), "redirected input: " + path.name)
        raw = path.read_bytes()
        report = json.loads(raw)
        archives = []
        names = set()
        selected = {}
        variants = set()
        if snapshot is not None and recipe in SKETCH_VARIANTS:
            prefix = report.get("case", {}).get("recipe", recipe) + "-solidworks-"
            variants = {prefix + variant["name"] + ".SLDPRT"
                        for variant in report.get("case", {}).get("options", {}).get("program", {}).get("variants", [])}
        for archive in report.get("archives", []):
            name = archive["file"]
            Require(name not in names, "duplicate archive filename: " + name)
            names.add(name)
            archive_path = Path(archive["path"])
            if snapshot is not None and ("-baseline-" in name or "-edit-" in name or name in variants):
                selected[name] = archive_path.read_bytes()
                pin = sha256(selected[name]).hexdigest()
            else:
                with archive_path.open("rb") as stream:
                    pin = file_digest(stream, "sha256").hexdigest()
            scope.setdefault("exposed_sources", set()).add(pin)
            archives.append((name, pin))
        if snapshot is not None:
            snapshot["reports"][role] = report
            snapshot["bytes"][id(report)] = selected
        inputs.append((role, sha256(raw).hexdigest(), archives))
    return inputs


def ResultKey(scope, recipe, plan, snapshot=None):
    inputs = ReadResultInputs(scope, recipe, plan["cases"], snapshot)
    return Digest([scope["settings"]["reader_revision"], scope["result_sources"], plan.get("kind"), inputs])


def EvaluateResult(scope, recipe, plan, snapshot):
    stage = Structure if plan.get("kind") == "structure" else Learn
    return stage(scope, recipe, snapshot["reports"], snapshot["bytes"], tuple(plan["cases"]))


def ComputeResult(scope, recipe, plan):
    from CaptureTools.Catalogue.Recipes.FixedChamferRegistry import KChamferStudyPairs
    from InferenceGrid.Authoring.Independent.ScalarExposure import Record
    snapshot = dict(reports={}, bytes={})
    key = ResultKey(scope, recipe, plan, snapshot)
    Record(scope["output"], scope.get("exposed_sources", set()) - scope.get("recorded_sources", set()), key)
    scope["recorded_sources"] = scope.get("exposed_sources", set()).copy()
    if recipe in KChamferStudyPairs:
        from InferenceGrid.Authoring.Independent.ChamferCorrelation import CaptureResult
        return CaptureResult(scope["output"], recipe)
    path = scope["output"] / "Results" / ("Input-" + key) / (recipe + ".json")
    if path.exists():
        result = Load(path)
        Require(ResultKey(scope, recipe, plan) == key, "result inputs changed during learning")
        return result
    try:
        result = EvaluateResult(scope, recipe, plan, snapshot)
    except Exception as exc:
        return dict(status="crashed", stage="learn", reason=type(exc).__name__ + ": " + str(exc),
                    traceback=traceback.format_exc())
    finally:
        snapshot.clear()
    Require(ResultKey(scope, recipe, plan) == key, "result inputs changed during learning")
    WriteNew(path, result)
    return result


def Results(scope, plans, held, *, schedule=True):
    results = {}
    for recipe, plan in plans.items():
        try:
            if "error" in plan:
                results[recipe] = dict(status="held", stage="plan", reason=plan["error"], traceback=plan.get("traceback"))
            elif recipe in scope["preflight_held"]:
                results[recipe] = dict(status="held", stage="preflight", reason=scope["preflight_held"][recipe])
            elif recipe in held:
                crash = scope["output"] / "Results" / "Crash" / (recipe + ".json")
                recorded = Load(crash) if crash.exists() else {}
                results[recipe] = recorded if recorded.get("revision") == scope["revision"] else dict(
                    status="held", stage="charge", reason=held[recipe])
            elif all((scope["output"] / "Captures" / recipe / (r + ".json")).exists() for r in plan["cases"]):
                future = scope["futures"].get(recipe)
                if future is None and not schedule:
                    continue
                if future is None:
                    future = scope["executor"].submit(ComputeResult, scope, recipe, plan)
                    scope["futures"][recipe] = future
                    future.add_done_callback(lambda f: ResultReady(scope))
                if future.done():
                    try:
                        results[recipe] = future.result()
                    except Exception as exc:
                        results[recipe] = dict(status="crashed", stage="learn", reason=type(exc).__name__ + ": " + str(exc),
                                               traceback="".join(traceback.format_exception(exc)))
                else:
                    results[recipe] = dict(status="pending result", stage="learn")
            else:
                folder = scope["output"] / "Captures" / recipe
                rejected = {p.stem: rejection for p in sorted(folder.glob("*.json"))
                            if (rejection := Load(p).get("native_rejection")) is not None}
                if rejected:
                    results[recipe] = dict(status="rejected", stage="capture", roles=rejected,
                                           reason=next(iter(rejected.values())))
        except (OSError, ValueError, KeyError, AttributeError, TypeError, IndexError) as exc:
            results[recipe] = dict(status="crashed", stage="receipt", reason=str(exc),
                                   traceback=traceback.format_exc())
    return results


def ResultReady(scope):
    with scope["result_lock"]:
        if "progress" in scope:
            plans, held, crashes, state = scope["progress"]
            results = Results(scope, plans, held, schedule=False)
            results.update(crashes)
            if state == "drained":
                for recipe in plans.keys() - results.keys():
                    results[recipe] = dict(status="exhausted", stage="charge",
                                           reason="registry allowance or batch capacity exhausted before all roles reported")
            Summary(scope, plans, results, state)


# the summary is the single progress surface for the loop and dashboard
def Summary(scope, plans, results, state):
    counts = {}
    for result in results.values():
        counts[result["status"]] = counts.get(result["status"], 0) + 1
    if state == "drained":
        from InferenceGrid.Authoring.Independent.ChamferCorrelation import RECIPES, Study
        if set(RECIPES) & plans.keys():
            Publish(scope["output"] / "ChamferStudy.json", Study(scope["output"]))
        rules = [dict(recipe=recipe, field=name, **field["selector"],
                      training_sources=result["training_sources"], validation_sources=result["validation_sources"])
                 for recipe, result in sorted(results.items()) if result["status"] == "qualified"
                 for name, field in sorted(result.get("fields", {}).items()) if field.get("selector")]
        exposed = sorted(scope.get("exposed_sources", set()) | {pin for result in results.values()
                          for key in ("training_sources", "validation_sources")
                          for pin in result.get(key, ())})
        from InferenceGrid.Authoring.Independent.ScalarExposure import History
        exposed = History(scope["output"], exposed)
        catalogue = dict(scalar_schema_version=2, exposure_checkpoint=Load(scope["output"] / "ScalarExposure.json"),
                         exposed_sources=exposed, reader_revision=scope["settings"]["reader_revision"], owner_revision=scope["revision"],
                         rules=rules, native_acceptance="not_established")
        folder = scope["output"] / "Scalars" / Digest(catalogue)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "ScalarCatalogue.json"
        Publish(path, catalogue)
        profile = dict(root=str(ROOT), revision=scope["revision"], working_only=True,
                       reader=dict(root=str(scope["reader"]), revision=catalogue["reader_revision"],
                                   scalar_catalogue=str(path), scalar_catalogue_sha256=sha256(path.read_bytes()).hexdigest()))
        Publish(folder / "ScalarRunner.json", profile)
        Publish(scope["output"] / "ScalarRunner.json", profile)
    Publish(scope["output"] / "Summary.json", dict(
        **({"experiment_drain": scope["experiment_drain"]} if state == "drained" and "experiment_drain" in scope else {}),
        state=state, pid=os.getpid(), updated=time.time(), revision=scope["revision"], recipes=len(plans),
        pending=len(plans) - len(results), counts=counts, native_acceptance="not_established",
        results={k: {f: v.get(f) for f in ("status", "stage", "reason")} for k, v in results.items()}))


def PreflightHolds(scope, mode, docs, dll):
    if mode is None:
        return {}
    from CaptureTools.Preflight import references, run
    output = scope["output"] / "Preflight.json"
    try:
        report = run(*references(docs, dll), output)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Preflight warning: {exc}", file=sys.stderr, flush=True)
        return {}
    counts = report["counts"]
    print(f'Preflight warning: {counts["errors"]} errors, {counts["warnings"]} warnings in {output}',
          file=sys.stderr, flush=True)
    held = {}
    if mode == "hold":
        for finding in report["findings"]:
            if finding["severity"] != "error" or not finding["builder"]:
                continue
            for recipe in finding["recipes"]:
                held.setdefault(recipe, []).append(f'{finding["file"]}:{finding["line"]}')
    return {recipe: "SolidWorks API preflight: " + ", ".join(sorted(set(locations)))
            for recipe, locations in held.items()}


def Progress(db, scope, plans, held, crashes, state, tickets=True):
    from RepairTickets import Tickets

    with scope["result_lock"]:
        # A submitted future may complete inline. Publish only after the terminal stop check.
        scope.pop("progress", None)
        results = Results(scope, plans, held, schedule=state != "stopped")
        results.update(crashes)
        if state == "drained":
            pending = plans.keys() - results.keys()
            for recipe in pending:
                results[recipe] = dict(status="exhausted", stage="charge",
                                       reason="registry allowance or batch capacity exhausted before all roles reported")
            if (tickets and not Tickets(db, scope, plans, results)) or (scope["output"] / "Stop.json").exists():
                for recipe in pending:
                    del results[recipe]
                state = "stopped"
        scope["progress"] = (plans, held.copy(), crashes.copy(), state)
        marker = scope["output"] / "ScalarExposurePending.json"
        pending = Load(marker) if state == "drained" and marker.exists() else None
        Summary(scope, plans, results, state)
        if pending is not None:
            with db:
                db.execute("begin immediate")
                if not db.execute("select 1 from charge where status='charged' limit 1").fetchone() and Load(marker) == pending:
                    marker.unlink()
    if tickets and state == "capturing":
        Tickets(db, scope, plans, results)


def DrainBoundary(db, scope, held):
    charges = db.execute("select recipe, role, request, status, charged from charge order by recipe, role").fetchall()
    return dict(config_sha256=sha256(scope["config_raw"]).hexdigest(), tools=scope["tools"],
                charges_sha256=Digest(charges), held=sorted(held), preflight_held=sorted(scope["preflight_held"]))


def ExperimentWake(config):
    """Advise a scheduler only. Every launch must still enter Run through the normal owner."""
    pending = PendingExperiment(Scope(config, existing=True))
    return dict(wake=True, capture_authorized=False, key=pending[0]) if pending else dict(wake=False, capture_authorized=False)


def PendingExperiment(scope, *, publish=False, following=False):
    """Select one batch from an unchanged drain without granting permission to run it."""
    idle = None
    if scope["settings"].get("experiments") is None:
        return idle
    stop = scope["output"] / "Stop.json"
    summary = scope["output"] / "Summary.json"
    state = Load(summary)
    if stop.exists() or state["state"] != "drained":
        return idle
    Require(state["revision"] == scope["revision"], "stale registry summary")
    boundary = state["experiment_drain"]
    scope["tools"] = Tools()
    scope["preflight_held"] = dict.fromkeys(boundary["preflight_held"], "held at registry drain")
    held = dict.fromkeys(boundary["held"], "held at registry drain")
    path = scope["guard_path"].parent / "ProgressCapture" / "RegistryQualification.sqlite3"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
        db.execute("begin")
        Require(boundary == DrainBoundary(db, scope, held), "registry drain inputs changed")
        Require(not db.execute("select 1 from charge where status='charged' limit 1").fetchone()
                and not db.execute("select 1 from pending_receipt limit 1").fetchone(), "registry settlement pending")
        requests = Experiments(scope)
        while True:
            batch = NextExperiments(db, scope, requests, held)
            if not batch:
                break
            labels = {label for label, _, _ in batch}
            selected = sorted(name for name in requests if Label(name) in labels)
            cases = {name: Digest(requests[name]['cases']) for name in selected}
            key = Digest([boundary, cases, [(name, role) for name, role, _ in batch]])
            marker = path.parent / "RegistryWakes" / (key + ".json")
            if not marker.exists():
                break
            held.update(dict.fromkeys(labels, "unchanged experiment wake already attempted"))
        if publish:
            Check(scope)
            Require(Load(summary) == state, "registry changed during experiment selection")
            if stop.exists():
                return idle
            ReportExperiments(scope, requests, held)
            ReportWithdrawn(db, scope, requests)
        if not batch:
            return idle
        if UnwantedExperiments(scope, batch, selected):
            if following:
                return idle
            raise ValueError("request changed during experiment wake check")
        Check(scope)
        Require(not stop.exists() and Load(summary) == state, "registry changed during experiment wake check")
        return key, boundary, held, requests, batch, marker, selected


# batches run until the plan or allowance is exhausted then results are learned
def Run(config, preflight=None, api_docs=None, swconst=None, *, follow=False):
    scope = Scope(config, existing=follow)
    claims = scope["guard_path"].parent / "ProgressCapture"
    claims.mkdir(exist_ok=True)
    with closing(sqlite3.connect(claims / "RegistryOwner.sqlite3", timeout=0)) as owner:
        owner.execute("BEGIN EXCLUSIVE")
        Check(scope)
        if not follow:
            return RunBatches(scope, preflight, api_docs, swconst)
        Require(scope["settings"].get("experiments") is not None, "following requires experiment settings")
        scope["following"] = True
        stop = scope["output"] / "Stop.json"
        while not stop.exists():
            Check(scope)
            Require(Load(scope["output"] / "Summary.json")["state"] == "drained",
                    "follow requires a completed owner drain")
            pending = PendingExperiment(scope, publish=True, following=True)
            if pending:
                turn = scope.copy()
                RunBatches(turn, preflight, api_docs, swconst, pending)
                scope["infrastructure_streak"] = turn.get("infrastructure_streak", 0)
            for _ in range(30):
                if stop.exists() or (scope["guard_path"].parent / "Stop.json").exists():
                    return
                time.sleep(1)


def RunBatches(scope, preflight, api_docs, swconst, pending=None):
    docs = scope["output"].parent.parent / "SwApiHelp"
    if preflight is None and api_docs is None and docs.is_dir():
        preflight, api_docs = "hold", docs
    scope["preflight_held"] = PreflightHolds(scope, preflight, api_docs, swconst)
    if pending:
        key, boundary, held, experiments, batch, marker, selected = pending
        Require(set(scope["preflight_held"]) <= set(boundary["preflight_held"]), "new preflight holds require a normal drain")
        scope["preflight_held"] = dict.fromkeys(boundary["preflight_held"], "held at registry drain")
    reader_source = str(scope["reader"] / "src")
    if sys.path[0] != reader_source:
        sys.path.insert(0, reader_source)
    import convert
    Require(Path(convert.__file__).resolve().is_relative_to(scope["reader"] / "src"), "unexpected reader")
    scope["tools"] = Tools()
    plans = Plans(scope)
    if not pending:
        Summary(scope, plans, {}, "planning")
    scope["result_sources"] = ResultSources()
    scope["futures"], scope["result_lock"] = {}, RLock()
    with ThreadPoolExecutor(max_workers=1) as executor, closing(Ledger(scope)) as db:
        scope["executor"] = executor
        stop = scope["output"] / "Stop.json"
        crashes = {}
        if pending:
            Check(scope)
            current = PendingExperiment(scope.copy(), following=True)
            if not current or current[0] != key or stop.exists():
                return
            marker.parent.mkdir(exist_ok=True)
            with marker.open("x", encoding="utf-8") as stream:
                json.dump(dict(key=key, revision=scope["revision"], requests=selected), stream)
                stream.flush()
                os.fsync(stream.fileno())
        else:
            RecoverReceipts(db, scope)
            retry = Retire(db, scope, plans)
            plans = dict(sorted(plans.items(), key=lambda row: row[0] not in retry))
            held = Orphans(db, scope)
        Progress(db, scope, plans, held, crashes, "capturing", tickets=False)
        selected_batch = pending
        while not stop.exists():
            if selected_batch is not None:
                selected_batch = None
            else:
                experiments = Experiments(scope)
                batch = [] if pending else (Next(db, scope, plans, held) or NextExperiments(db, scope, experiments, held))
            ReportExperiments(scope, experiments, held)
            ReportWithdrawn(db, scope, experiments)
            if not batch:
                if scope["settings"].get("experiments") is not None:
                    scope["experiment_drain"] = DrainBoundary(db, scope, held)
                break
            Check(scope)
            try:
                if not AwaitCapacity(scope, batch, stop):
                    break
                Check(scope)
                if stop.exists():
                    break
                if UnwantedExperiments(scope, batch, experiments):
                    continue
                held.update(Capture(db, scope, batch, experiments) or {})
            except Exception as exc:
                from CaptureTools.Catalogue.SolidWorks.SolidRecovery import SolidRecovery, UNSAFE_NATIVE_EXIT
                if isinstance(exc, SolidRecovery) and exc.status == UNSAFE_NATIVE_EXIT:
                    raise
                stack = traceback.format_exc()
                held.update(Orphans(db, scope))
                for recipe, role, case in batch:
                    if not (scope["output"] / "Captures" / recipe / (role + ".json")).exists():
                        held[recipe] = str(exc)
                        if recipe not in plans:
                            continue
                        crash = crashes.setdefault(recipe, dict(status="crashed", stage="capture", reason=str(exc),
                                                                 traceback=stack, roles={}))
                        crash["roles"][role] = case
                for recipe in {row[0] for row in batch} & crashes.keys():
                    path = scope["output"] / "Results" / "Crash" / (recipe + ".json")
                    path.parent.mkdir(parents=True, exist_ok=True)
                    Publish(path, dict(crashes[recipe], revision=scope["revision"]))
                Progress(db, scope, plans, held, crashes, "capturing")
                Check(scope)
            else:
                held.update(Orphans(db, scope))
                Progress(db, scope, plans, held, crashes, "capturing")
        for future in list(scope["futures"].values()):
            try:
                future.result()
            except Exception:
                pass
        Progress(db, scope, plans, held, crashes, "stopped" if stop.exists() else "drained")


if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src")]
    from CaptureTools.Preflight import add_reference_options
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--preflight", nargs="?", const="warn", choices=("warn", "hold"))
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--follow-experiments", action="store_true", help="serve queued experiments after an authorized registry drain")
    modes.add_argument("--experiment-wake", action="store_true", help="report pending experiment work without capturing")
    add_reference_options(parser)
    args = parser.parse_args()
    if args.experiment_wake:
        print(json.dumps(ExperimentWake(args.config.resolve(strict=True)), sort_keys=True))
    else:
        Run(args.config.resolve(strict=True), args.preflight, args.api_docs, args.swconst, follow=args.follow_experiments)
