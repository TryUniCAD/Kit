from collections import defaultdict
from pathlib import Path

from Investigator.Storage import digest, read, record
from Records import digest as case_digest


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
        assignments[key] = {"feature": feature, "quantity": quantity, "cases": sorted(members),
                            "withheld_case": max(members)}
    for identity in sorted(identities - assigned):
        key = digest(["unpaired", identity])
        assignments[key] = {"feature": features[identity], "quantity": None, "cases": [identity],
                            "withheld_case": identity}
    return assignments


class HostHoldouts:
    def __init__(self, directory):
        self.directory = Path(directory) / "HostHoldouts"
        self.plans = {}
        self.cases = set()
        self.protected = set()

    def admit(self, plan):
        pin = digest(plan)
        if pin in self.plans:
            return self.plans[pin]
        discovery = []
        blocked = set()
        for identity, selection in plan["samples"].items():
            case = {key: value for key, value in selection["case"].items() if key != "id"}
            if identity != "solidworks:" + case_digest(case)[:16]:
                continue
            self.cases.add(identity)
            if case["recipe"] == "P05" or plan.get("mode") not in (None, "discovery"):
                blocked.add(identity)
            else:
                discovery.append((identity, selection["feature"], case))
        assignments = cohorts_for(discovery)
        planned = {"schema": 2, "plan_sha256": pin, "assignments": assignments,
                   "blocked_cases": sorted(blocked | {row["withheld_case"] for row in assignments.values()})}
        path = self.directory / "PlansV2" / (pin + ".json")
        if path.exists() and read(path) != planned:
            raise ValueError("stored full-plan host holdouts changed")
        # A case protection survives all later plans and catalogue snapshots.
        for identity in planned["blocked_cases"]:
            value = {"schema": 1, "case": identity}
            target = self.directory / "Cases" / (digest(identity) + ".json")
            if target.exists():
                if read(target) != value:
                    raise ValueError("stored host holdout case changed")
            else:
                record(target, value)
        if not path.exists():
            record(path, planned)
        self.protected.update(planned["blocked_cases"])
        self.plans[pin] = assignments
        return assignments

    def counterparts(self, plan, identity, quantity=None):
        return {row["withheld_case"] for row in self.admit(plan).values()
                if identity in row["cases"] and (quantity is None or row["quantity"] == quantity)}

    def excluded(self):
        return self.protected | {identity for identity in self.cases
                                 if (self.directory / "Cases" / (digest(identity) + ".json")).is_file()}
