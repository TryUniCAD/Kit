from pathlib import Path

from Investigator.Storage import digest, read, record
from Records import digest as case_digest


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
        cohorts = {}
        blocked = set()
        for identity, selection in plan["samples"].items():
            case = {key: value for key, value in selection["case"].items() if key != "id"}
            if identity != "solidworks:" + case_digest(case)[:16]:
                continue
            self.cases.add(identity)
            if case["recipe"] == "P05" or plan.get("mode") not in (None, "discovery"):
                blocked.add(identity)
            else:
                cohorts.setdefault(selection["feature"], []).append(identity)
        assignments = {feature: max(cases) for feature, cases in cohorts.items()}
        planned = {"schema": 1, "plan_sha256": pin, "assignments": assignments,
                   "blocked_cases": sorted(blocked | set(assignments.values()))}
        path = self.directory / "Plans" / (pin + ".json")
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

    def excluded(self):
        return self.protected | {identity for identity in self.cases
                                 if (self.directory / "Cases" / (digest(identity) + ".json")).is_file()}
