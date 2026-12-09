from collections import defaultdict
from contextlib import contextmanager
import os
from pathlib import Path
from time import sleep

from Investigator.Storage import digest, read, record
from Records import digest as case_digest
from Supervisor import Busy, lock


def cohorts_for(samples):
    projected = defaultdict(dict)
    identities = set()
    features = {}
    for identity, feature, case in samples:
        identities.add(identity)
        features[identity] = feature
        parameters = case.get("parameters", {})
        options = {key: value for key, value in case.get("options", {}).items() if key != "program"}
        fixed_case = {key: value for key, value in case.items() if key not in {"parameters", "options"}}
        for quantity in sorted(parameters) or [None]:
            fixed = {name: value for name, value in parameters.items() if name != quantity}
            key = digest([feature, fixed_case, options, quantity, fixed])
            projected[(key, feature, quantity)][identity] = (
                digest(parameters[quantity]) if quantity is not None else None
            )
    assigned = set()
    assignments = {}
    for (key, feature, quantity), members in projected.items():
        if len(set(members.values())) < 2:
            continue
        assigned.update(members)
        assignments[key] = {"feature": feature, "quantity": quantity, "cases": sorted(members)}
    for identity in sorted(identities - assigned):
        key = digest(["unpaired", identity])
        assignments[key] = {"feature": features[identity], "quantity": None, "cases": [identity]}
    return assignments


class HostHoldouts:
    def __init__(self, directory):
        self.directory = Path(directory) / "HostHoldouts"
        self.plans = {}
        self.cases = set()
        self.protected = set()

    @contextmanager
    def ownership(self):
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        while True:
            try:
                descriptor = lock(self.directory / "Admission.lock")
                break
            except Busy:
                sleep(0.05)
        try:
            yield
        finally:
            os.close(descriptor)

    def path(self, kind, identity):
        return self.directory / kind / (digest(identity) + ".json")

    def marker(self, path, value):
        if path.exists():
            if read(path) != value:
                raise ValueError("stored host evidence custody changed")
        else:
            record(path, value)

    def write_disclosures(self, identities):
        safe = {identity for identity in identities if not self.path("Cases", identity).exists()}
        for identity in sorted(safe):
            self.marker(self.path("Disclosed", identity), {"schema": 1, "case": identity})
        return safe

    def mark_disclosed(self, identities):
        with self.ownership():
            return self.write_disclosures(set(identities) - self.protected)

    def import_legacy(self, pin, cases):
        prior = self.directory / "Plans" / (pin + ".json")
        if prior.exists():
            self.write_disclosures(cases)
        migration = self.directory / "LegacyV2Imported.json"
        if not migration.exists():
            for path in sorted((self.directory / "PlansV2").glob("*.json")):
                previous = read(path)
                for cohort in previous["assignments"].values():
                    self.write_disclosures(cohort["cases"])
            self.marker(migration, {"schema": 1})

    def admit(self, plan):
        pin = digest(plan)
        if pin in self.plans:
            return self.plans[pin]
        discovery = []
        blocked = set()
        roster = set()
        for identity, selection in plan["samples"].items():
            case = {key: value for key, value in selection["case"].items() if key != "id"}
            if identity != "solidworks:" + case_digest(case)[:16]:
                continue
            roster.add(identity)
            if case["recipe"] == "P05" or plan.get("mode") not in (None, "discovery"):
                blocked.add(identity)
            else:
                discovery.append((identity, selection["feature"], case))
        assignments = cohorts_for(discovery)
        path = self.directory / "PlansV3" / (pin + ".json")
        with self.ownership():
            self.import_legacy(pin, roster)
            if path.exists():
                planned = read(path)
                if (planned["schema"] != 3 or planned["plan_sha256"] != pin
                    or {key: {k: v for k, v in row.items() if k != "withheld_case"}
                        for key, row in planned["assignments"].items()} != assignments):
                    raise ValueError("stored full-plan host holdouts changed")
            else:
                quarantined = set(blocked)
                for key, row in sorted(assignments.items()):
                    candidates = [identity for identity in row["cases"]
                                  if not self.path("Disclosed", identity).exists()]
                    if not candidates:
                        quarantined.update(row["cases"])
                        row["withheld_case"] = None
                        continue
                    previous = [identity for identity in candidates if self.path("Cohorts/" + key, identity).exists()]
                    protected = [identity for identity in candidates if self.path("Cases", identity).exists()]
                    withheld = max(previous or protected or candidates)
                    row["withheld_case"] = withheld
                    self.marker(self.path("Cases", withheld), {"schema": 1, "case": withheld})
                    self.marker(self.path("Cohorts/" + key, withheld), {"schema": 1, "case": withheld})
                for identity in sorted(blocked):
                    if not self.path("Disclosed", identity).exists():
                        self.marker(self.path("Cases", identity), {"schema": 1, "case": identity})
                planned = {"schema": 3, "plan_sha256": pin, "assignments": assignments,
                           "blocked_cases": sorted(quarantined)}
                record(path, planned)
        self.cases.update(roster)
        self.protected.update(planned["blocked_cases"])
        self.plans[pin] = planned["assignments"]
        return self.plans[pin]

    def counterparts(self, plan, identity, quantity=None):
        return {row["withheld_case"] for row in self.admit(plan).values()
                if row["withheld_case"] is not None and identity in row["cases"]
                and (quantity is None or row["quantity"] == quantity)}

    def excluded(self):
        return self.protected | {identity for identity in self.cases
                                 if (self.directory / "Cases" / (digest(identity) + ".json")).is_file()}
