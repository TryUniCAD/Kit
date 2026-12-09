import json
from collections import Counter
from pathlib import Path

from CatalogueReplay import capture_inputs, choose_cases, json_bytes, pinned_file, sha256
from GapRepair.Groups import collect, public_finding
from Investigator.Storage import digest, record, read, git
from convert.adapters.solidworks.Container.Container import SldprtArchive
from math import isclose, isfinite
from Records import digest as case_digest
from Investigator.NativeScalar import native_scalar
from GapRepair.CatalogueBinding import validate_catalogue
from Investigator.HostHoldouts import HostHoldouts


class Evidence:
    def __init__(self, catalogues, directory, holdout_store=None, intake=None, historical_catalogues=(),
                 historical_investigators=None, historical_configurations=None):
        self.directory = directory
        self.holdouts = HostHoldouts(holdout_store if holdout_store is not None else directory)
        self.reader_revision = git(Path(__file__).resolve().parents[3], "rev-parse", "HEAD")
        self.catalogues = []
        self.cases = {}
        self.groups = {}
        self.datasets = {}
        self.index = {}
        saved = directory / "FailureIndex.json"
        if saved.is_file() and read(saved).get("reader_revision") == self.reader_revision:
            index = read(saved)
            entries = ({key: read(directory / "FailureGroups" / self.reader_revision / (key + ".json")) for key in index["groups"]}
                       if index.get("schema") == 1 else index)
            self.groups = {key: (value["key"], value["group"], value["cases"], Path(value["store"]))
                           for key, value in entries.items()}
        validated = [(descriptor, *validate_catalogue(descriptor)) for descriptor in catalogues]
        self.holdouts.recover_history([*historical_catalogues, *((descriptor["sha256"], report)
                                    for descriptor, report, _ in validated)], intake,
                                    investigator_sources=historical_investigators,
                                    investigator_fallback=historical_catalogues,
                                    investigator_configurations=historical_configurations)
        for descriptor, report, plan in validated:
            if report["plan_sha256"] != plan["inputs_sha256"]:
                raise ValueError("capture result and authoring plan pins disagree")
            entry = {"report": report, "store": Path(descriptor["store"]), "plan": plan, "identity": descriptor["sha256"]}
            self.holdouts.admit(plan, entry["identity"])
            self.catalogues.append(entry)
            for identity, sample in report["samples"].items():
                selection = plan["samples"].get(identity)
                if sample.get("native_verified") is not True or selection is None:
                    continue
                feature = selection["feature"]
                case = {key: value for key, value in selection["case"].items() if key != "id"}
                if identity != "solidworks:" + case_digest(case)[:16] or case["recipe"] == "P05":
                    continue
                self.index.setdefault(feature, []).append((entry, identity, selection))

    def planned_holdouts(self, entry, identity, quantity=None):
        return self.holdouts.counterparts(entry["plan"], identity, quantity, catalogue_sha256=entry["identity"])

    def excluded_cases(self):
        return self.holdouts.excluded() | {
            dataset["samples"][-1]["case"] for dataset in self.datasets.values() if dataset.get("samples")
        }

    def discovery_cases(self, group, *, catalogue_sha256=None, disclose=False):
        protected = self.excluded_cases()
        allowed = {identity for indexes in self.index.values() for entry, identity, _ in indexes
                   if (catalogue_sha256 is None or entry["identity"] == catalogue_sha256)
                   and entry["plan"].get("mode") in (None, "discovery")}
        candidates = set(group["cases"]) & (allowed - protected)
        if disclose:
            candidates = self.holdouts.mark_disclosed(candidates)
        return {identity: rows for identity, rows in group["cases"].items() if identity in candidates}

    def provider_context(self, context, *, share_failure_evidence=False):
        from Investigator.GuardDiagnostics import GUARDS

        seal = digest(sorted(self.excluded_cases()))
        approved_guards = set(GUARDS.values())
        approved_types = {"ValueError", "TypeError", "KeyError", "SyntaxError", "EmptyPropOwner"}

        def guard_summary(value):
            output = []
            for row in value.get("observations", []):
                if (isinstance(row, dict) and row.get("guard") in approved_guards
                    and row.get("exception_type") in approved_types):
                    pin = row.get("source_sha256", "")
                    if isinstance(pin, str) and len(pin) == 64 and all(char in "0123456789abcdef" for char in pin):
                        output.append({key: row[key] for key in ("guard", "exception_type", "source_sha256")})
            return {"observations": output}

        def project(value, current=False, tool=None):
            if isinstance(value, list):
                return [project(item, current, tool) for item in value]
            if not isinstance(value, dict):
                return value
            action = value.get("action")
            if isinstance(action, dict):
                tool = action.get("tool")
            current = current or value.get("host_holdout_sha256") == seal
            output = {}
            for key, child in value.items():
                if key == "host_holdout_sha256" or (key == "reason" and isinstance(action, dict)):
                    continue
                if key == "values" and ("capture_id" in value or tool == "capture"):
                    continue
                if key == "failures" and (not current or not share_failure_evidence):
                    if share_failure_evidence and tool == "replay_rejection" and isinstance(child, dict):
                        output[key] = guard_summary(child)
                    continue
                if key == "gaps" and tool == "failure_groups" and not current:
                    continue
                if key in {"examples", "discovery_values", "hypotheses"} and not current:
                    continue
                output[key] = project(child, current, tool)
            return output

        return project(context)

    def public_projection(self, result):
        return {**result, "host_holdout_sha256": digest(sorted(self.excluded_cases()))}

    def overview(self):
        return {"features": [{"feature": key, "native_verified_cases": len(value)}
                             for key, value in sorted(self.index.items())],
                "raw_assets": "local_only", "validation_samples": "withheld from agent"}

    def failures(self, feature):
        if feature not in self.index:
            raise ValueError("feature has no retained independently verified captures")
        wanted = self.index[feature]
        all_groups = {}
        for entry in self.catalogues:
            identities = {identity for owner, identity, _ in wanted if owner is entry}
            if not identities:
                continue
            selected = {**entry["report"], "samples": {key: value for key, value in entry["report"]["samples"].items()
                        if key in identities}}
            groups, cases = collect(selected, entry["store"], self.directory / "Grouping" / self.reader_revision / digest([feature, sorted(identities)]))
            for key, group in groups.items():
                handle = "gap-" + digest([entry["identity"], key])[:16]
                self.groups[handle] = (key, group, cases, entry["store"])
                public_cases = self.discovery_cases(group, catalogue_sha256=entry["identity"], disclose=True)
                if public_cases:
                    all_groups[handle] = public_finding(group["rule"], public_cases)
        for key, value in self.groups.items():
            record(self.directory / "FailureGroups" / self.reader_revision / (key + ".json"), {"key": value[0], "group": value[1],
                   "cases": value[2], "store": str(value[3])})
        previous = self.directory / "FailureIndex.json"
        if previous.exists() and read(previous).get("reader_revision") != self.reader_revision:
            original = read(previous)
            record(self.directory / "FailureIndexes" / (digest(original) + ".json"), original)
        record(previous, {"schema": 1, "reader_revision": self.reader_revision, "groups": sorted(self.groups)})
        return self.public_projection({"feature": feature,
                                       "gaps": [{"id": key, **value} for key, value in sorted(all_groups.items())]})

    def dataset(self, feature, quantity):
        self.require_independence()
        key = digest([feature, quantity])
        if key in self.datasets:
            cached = self.datasets[key]
            if not any(row["case"] in self.excluded_cases() for row in cached["samples"][:-1]):
                return cached
            del self.datasets[key]
        available = self.index.get(feature, [])
        protected = self.excluded_cases()
        rows = []
        seen = set()
        for entry, identity, selection in available:
            if entry["plan"].get("mode") not in (None, "discovery"):
                continue
            withheld = identity in self.planned_holdouts(entry, identity, quantity)
            if identity in protected and not withheld:
                continue
            params = selection["case"]["parameters"]
            value = params.get(quantity)
            if type(value) not in (int, float):
                continue
            controls = {"parameters": {name: item for name, item in params.items() if name != quantity},
                        "recipe": selection["case"]["recipe"],
                        "native_source_revision": entry["plan"].get("source_revision"),
                        "options": {name: item for name, item in selection["case"].get("options", {}).items() if name != "program"}}
            control_key = digest(controls)
            rows.append((control_key, value, entry, identity, withheld))
        if not rows:
            raise ValueError("quantity has no recorded native parameter controls")
        with_holdout = {row[0] for row in rows if row[-1]}
        usable = Counter(row[0] for row in rows if not row[-1] and row[0] in with_holdout)
        if not usable:
            raise ValueError("native controls lack their full-plan withheld comparison case")
        common = usable.most_common(1)[0][0]
        samples = []
        heldout = None
        for control_key, value, entry, identity, withheld in sorted(rows, key=lambda row: (row[0], row[-1], row[1], row[3])):
            if control_key != common or value in seen or (withheld and heldout is not None):
                continue
            case = choose_cases(entry["report"], [identity])[0]
            _, _, _, sources, bounds, _, _ = capture_inputs(case, entry["store"])
            names = [name for name in sources if "-baseline-a." in name]
            if len(names) != 1 or bounds[names[0]]["independent"] is not True:
                continue
            raw = sources[names[0]]
            observed = bounds[names[0]]["observations"]
            # requested parameters never stand in for native readback
            actual = native_scalar(observed, feature, quantity)
            if actual is None:
                continue
            if not isclose(value, actual, rel_tol=1e-10, abs_tol=1e-10):
                continue
            streams = SldprtArchive.from_bytes(raw).Streams
            selected = {"case": identity, "value": actual, "raw_sha256": sha256(raw),
                        "streams": streams, "native_report_sha256": bounds[names[0]]["report_sha256"]}
            if withheld:
                heldout = selected
            else:
                samples.append(selected)
            seen.add(value)
        if len(samples) < 2 or heldout is None:
            raise ValueError("need three independent native readback scalar controls from a supported unique feature operation")
        samples = samples[:7]
        lanes = set.intersection(*(set(sample["streams"]) for sample in samples))
        samples.append(heldout)
        streams = {"stream-" + digest(name)[:12]: name for name in sorted(lanes)}
        dataset = {"feature": feature, "quantity": quantity, "samples": samples,
                   "streams": streams, "discovery_count": len(samples) - 1}
        self.datasets[key] = dataset
        return dataset

    def inventory(self, feature, quantity):
        status = self.holdouts.independence_status()
        if status["status"] == "independent_evidence_blocked":
            return status
        data = self.dataset(feature, quantity)
        self.mark_dataset_disclosed(data)
        return self.public_projection({"feature": feature, "quantity": quantity,
                "discovery_values": [sample["value"] for sample in data["samples"][:-1]],
                "total_native_controls": len(data["samples"]),
                "discovery_controls": len(data["samples"]) - 1,
                "withheld_cases": 1,
                "withheld_policy": "one usable native control is intentionally omitted from discovery_values; its value and layout remain local for validation; omission is not missing capture or readback evidence and must not trigger recapture",
                "streams": [{"id": key, "role": "resolved" if "ResolvedFeatures" in name else
                             "partition" if "Partition" in name else "other",
                            "size_bytes": min(len(sample["streams"][name]) for sample in data["samples"][:-1])}
                            for key, name in data["streams"].items()]})

    def correlate(self, feature, quantity, stream_id, start=0, length=65536):
        status = self.holdouts.independence_status()
        if status["status"] == "independent_evidence_blocked":
            return status
        try:
            from InferenceSearch import search_fields
        except ImportError:
            return {"status": "capability_unavailable", "capability": "numerical_inference_runtime"}
        data = self.dataset(feature, quantity)
        name = data["streams"].get(stream_id)
        if name is None or type(start) is not int or start < 0 or type(length) is not int or not 1 <= length <= 262144:
            raise ValueError("correlation needs an available opaque stream and bounded span")
        unit = "mm" if quantity.endswith("_mm") else "deg" if quantity.endswith("_deg") else "ratio"
        scales = [1, 0.001] if unit == "mm" else [1]
        encodings = [{"type": kind, "endian": endian, "unit": unit, "scale": scale, "offset": 0}
                     for kind in ("f64", "f32", "i32") for endian in ("little", "big") for scale in scales]
        rows = []
        for index, sample in enumerate(data["samples"]):
            raw = sample["streams"].get(name, b"")
            if start >= len(raw):
                if index == len(data["samples"]) - 1:
                    return {"status": "withheld_validation_unavailable", "withheld_cases": 1}
                raise ValueError("correlation span starts past a retained stream")
            rows.append({"id": f"sample-{index}", "lineage": f"lineage-{index}", "sha256": sample["raw_sha256"],
                         "stream": "selected-stream", "data": raw, "start": start,
                         "length": min(length, len(raw) - start), "value": sample["value"], "controls": {}})
        try:
            result = search_fields(rows[:-1], rows[-1:], encodings=encodings)
        except ValueError as error:
            if "hypothesis limit" not in str(error):
                raise
            return {"status": "ambiguous_span", "action": "narrow the span or request distinguishing native controls"}
        receipt = digest([feature, quantity, stream_id, start, length, result])
        self.mark_dataset_disclosed(data)
        record(self.directory / "Findings" / (receipt + ".json"), result)
        return self.public_projection({"status": result["status"], "evidence_id": receipt, "confidence": "not found",
                "loader_analysis_required": True, "withheld_cases": 1,
                "hypotheses": [{"id": row["id"], "relative_offset": row["relative_offset"], "width": row["width"],
                                "encoding": row["encoding"], "validation": row["confidence"]}
                               for row in result["hypotheses"]],
                "counterexample_count": len(result["counterexamples"]),
                "warning": "correlation is not a confirmed format rule; loader evidence and independent qualification are still required"})

    def mark_dataset_disclosed(self, dataset):
        self.require_independence()
        cases = {sample["case"] for sample in dataset["samples"][:-1]}
        if self.holdouts.mark_disclosed(cases) != cases:
            raise ValueError("native discovery controls changed during analysis")

    def require_independence(self):
        if self.holdouts.independence_status()["status"] == "independent_evidence_blocked":
            raise ValueError("independent evidence blocked by unattributed historical capture exposure")

    def add_capture(self, directory):
        path = directory / "CatalogueResult.json"
        raw = path.read_bytes()
        plan_bytes = (directory / "AuthoringPlan.json").read_bytes()
        entry = {"report": json.loads(raw), "store": directory / "Store", "plan": json.loads(plan_bytes), "identity": sha256(raw)}
        if entry["report"]["plan_sha256"] != entry["plan"]["inputs_sha256"]:
            raise ValueError("fresh capture plan differs from its result pin")
        selected = [identity for identity, sample in entry["report"]["samples"].items() if sample.get("native_verified") is True]
        if entry["report"].get("native_verified_samples", len(selected)) != len(selected):
            raise ValueError("declared native count differs from the verified sample roster")
        for case in choose_cases(entry["report"], selected) if selected else []:
            identity = case[0]
            selection = entry["plan"]["samples"][identity]
            expected = {key: value for key, value in selection["case"].items() if key != "id"}
            if identity != "solidworks:" + case_digest(expected)[:16] or expected["recipe"] == "P05":
                raise ValueError("fresh capture plan contains a mismatched or reserved case")
            capture_inputs(case, entry["store"])
        self.catalogues = [prior for prior in self.catalogues if prior["store"] != entry["store"]]
        for feature in list(self.index):
            self.index[feature] = [row for row in self.index[feature] if row[0]["store"] != entry["store"]]
        self.catalogues.append(entry)
        self.holdouts.recover_history([(entry["identity"], entry["report"])])
        self.holdouts.admit(entry["plan"], entry["identity"])
        for identity, sample in entry["report"]["samples"].items():
            if sample.get("native_verified") is True:
                selection = entry["plan"]["samples"][identity]
                self.index.setdefault(selection["feature"], []).append((entry, identity, selection))
        self.datasets.clear()
        stage = "complete" if selected and len(selected) == len(entry["report"]["samples"]) else "partial" if selected else "no_verified_samples"
        return {"status": "native_evidence_available" if selected else "native_capture_incomplete",
                "catalogue_status": entry["report"]["status"], "native_stage": stage, "native_verified_cases": len(selected),
                "capture_receipt": digest(raw), "portable_complete": False, "native_acceptance": "not_established"}
