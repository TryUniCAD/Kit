import json
from collections import Counter
from pathlib import Path

from CatalogueReplay import capture_inputs, choose_cases, json_bytes, pinned_file, sha256
from GapRepair.Groups import collect, public_finding
from Investigator.Storage import digest, record, read, git
from convert.adapters.solidworks.Container.Container import SldprtArchive
from math import isclose, isfinite
from Records import digest as case_digest
from Investigator.NativeDepth import primary_depth


class Evidence:
    def __init__(self, catalogues, directory):
        self.directory = directory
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
        for descriptor in catalogues:
            path = Path(descriptor["report"])
            report = json.loads(pinned_file(path, descriptor["sha256"]))
            plan_path = path.parent / "AuthoringPlan.json"
            plan = json.loads(pinned_file(plan_path, descriptor["plan_sha256"]))
            if report["plan_sha256"] != plan["inputs_sha256"]:
                raise ValueError("capture result and authoring plan pins disagree")
            entry = {"report": report, "store": Path(descriptor["store"]), "plan": plan, "identity": descriptor["sha256"]}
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
                all_groups[handle] = public_finding(group["rule"], group["cases"])
        for key, value in self.groups.items():
            record(self.directory / "FailureGroups" / self.reader_revision / (key + ".json"), {"key": value[0], "group": value[1],
                   "cases": value[2], "store": str(value[3])})
        previous = self.directory / "FailureIndex.json"
        if previous.exists() and read(previous).get("reader_revision") != self.reader_revision:
            original = read(previous)
            record(self.directory / "FailureIndexes" / (digest(original) + ".json"), original)
        record(previous, {"schema": 1, "reader_revision": self.reader_revision, "groups": sorted(self.groups)})
        return {"feature": feature, "gaps": [{"id": key, **value} for key, value in sorted(all_groups.items())]}

    def dataset(self, feature, quantity):
        key = digest([feature, quantity])
        if key in self.datasets:
            return self.datasets[key]
        available = self.index.get(feature, [])
        rows = []
        seen = set()
        for entry, identity, selection in available:
            params = selection["case"]["parameters"]
            value = params.get(quantity)
            if type(value) not in (int, float):
                continue
            controls = {"parameters": {name: item for name, item in params.items() if name != quantity},
                        "recipe": selection["case"]["recipe"],
                        "native_source_revision": entry["plan"].get("source_revision"),
                        "options": {name: item for name, item in selection["case"].get("options", {}).items() if name != "program"}}
            control_key = digest(controls)
            rows.append((control_key, value, entry, identity, selection))
        if not rows:
            raise ValueError("quantity has no recorded native parameter controls")
        common = Counter(row[0] for row in rows).most_common(1)[0][0]
        samples = []
        for control_key, value, entry, identity, selection in sorted(rows, key=lambda row: (row[0], row[1], row[3])):
            if control_key != common or value in seen:
                continue
            case = choose_cases(entry["report"], [identity])[0]
            _, _, _, sources, bounds, _, _ = capture_inputs(case, entry["store"])
            names = [name for name in sources if "-baseline-a." in name]
            if len(names) != 1 or bounds[names[0]]["independent"] is not True:
                continue
            raw = sources[names[0]]
            observed = bounds[names[0]]["observations"]
            # requested parameters never stand in for native readback
            measured = primary_depth(observed) if quantity == "depth_mm" else None
            if measured is None:
                continue
            actual = measured * 1000
            if not isclose(value, actual, rel_tol=1e-10, abs_tol=1e-10):
                continue
            streams = SldprtArchive.from_bytes(raw).Streams
            samples.append({"case": identity, "value": actual, "raw_sha256": sha256(raw),
                            "streams": streams, "native_report_sha256": bounds[names[0]]["report_sha256"]})
            seen.add(value)
        if len(samples) < 3:
            raise ValueError("need three native readback scalar controls; currently only unique primary extrusion depth is supported")
        samples = samples[:8]
        lanes = set.intersection(*(set(sample["streams"]) for sample in samples))
        streams = {"stream-" + digest(name)[:12]: name for name in sorted(lanes)}
        dataset = {"feature": feature, "quantity": quantity, "samples": samples,
                   "streams": streams, "discovery_count": len(samples) - 1}
        self.datasets[key] = dataset
        return dataset

    def inventory(self, feature, quantity):
        data = self.dataset(feature, quantity)
        return {"feature": feature, "quantity": quantity,
                "discovery_values": [sample["value"] for sample in data["samples"][:-1]],
                "total_native_controls": len(data["samples"]),
                "discovery_controls": len(data["samples"]) - 1,
                "withheld_cases": 1,
                "withheld_policy": "one usable native control is intentionally omitted from discovery_values; its value and layout remain local for validation; omission is not missing capture or readback evidence and must not trigger recapture",
                "streams": [{"id": key, "role": "resolved" if "ResolvedFeatures" in name else
                             "partition" if "Partition" in name else "other",
                             "size_bytes": min(len(sample["streams"][name]) for sample in data["samples"])}
                            for key, name in data["streams"].items()]}

    def correlate(self, feature, quantity, stream_id, start=0, length=65536):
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
            raw = sample["streams"][name]
            if start >= len(raw):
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
        record(self.directory / "Findings" / (receipt + ".json"), result)
        return {"status": result["status"], "evidence_id": receipt, "confidence": "not found",
                "loader_analysis_required": True, "withheld_cases": 1,
                "hypotheses": [{"id": row["id"], "relative_offset": row["relative_offset"], "width": row["width"],
                                "encoding": row["encoding"], "validation": row["confidence"]}
                               for row in result["hypotheses"]],
                "counterexample_count": len(result["counterexamples"]),
                "warning": "correlation is not a confirmed format rule; loader evidence and independent qualification are still required"}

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
        for identity, sample in entry["report"]["samples"].items():
            if sample.get("native_verified") is True:
                selection = entry["plan"]["samples"][identity]
                self.index.setdefault(selection["feature"], []).append((entry, identity, selection))
        self.datasets.clear()
        stage = "complete" if selected and len(selected) == len(entry["report"]["samples"]) else "partial" if selected else "no_verified_samples"
        return {"status": "native_evidence_available" if selected else "native_capture_incomplete",
                "catalogue_status": entry["report"]["status"], "native_stage": stage, "native_verified_cases": len(selected),
                "capture_receipt": digest(raw), "portable_complete": False, "native_acceptance": "not_established"}
