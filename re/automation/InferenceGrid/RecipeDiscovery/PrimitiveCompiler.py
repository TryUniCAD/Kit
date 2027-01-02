# SPDX-License-Identifier: MIT
"""Infer a reusable sketch construction from aligned geometric observations."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re

from Records import digest, label

SNAPSHOT = Path(__file__).resolve().parents[4] / "re/solidworks/PlannerCatalog/Sources/ApiSnapshot.json"
API_PIN = "41dce9b373864e2d432257f4907dea72c74465951852fbe2241041110b6d0f22"


def inventory():
    raw = SNAPSHOT.read_bytes()
    if sha256(raw).hexdigest() != API_PIN:
        raise ValueError("unreviewed API inventory")
    methods, held = {}, []
    for library in json.loads(raw)["libraries"]:
        for interface in library["types"]:
            if interface["name"] != "ISketchManager":
                continue
            for method in interface["functions"]:
                name, args = method["name"], method["parameters"]
                if not name.startswith("Create"):
                    continue
                if (not re.fullmatch(r"Create[A-Za-z0-9]+", name) or not args
                        or method["invkind"] != 1 or method["optional_count"]
                        or not all(p["type"] == {"vartype": 5} and p["flags"] == 1
                                   and re.fullmatch(r"[XYZ][A-Za-z0-9]*|Radius", p["name"])
                                   for p in args)):
                    held.append({"name": name, "id": method["id"], "reason": "requires non-coordinate operation or unsupported signature"})
                    continue
                names = [p["name"] for p in args]
                if name in methods or len(names) != len(set(names)):
                    raise ValueError("ambiguous native signature")
                methods[name] = names
    return {"constructors": methods, "held": held, "api_sha256": API_PIN}


def constructors():
    return inventory()["constructors"]


def number(value):
    if type(value) not in (int, float) or not -10000 <= value <= 10000:
        raise ValueError("expected finite millimetres within the working envelope")
    return Fraction(str(value))


def expressions(names):
    yield ()
    for i in range(len(names)):
        for factor in (-2, -1, -0.5, 0.5, 1, 2):
            yield ((i, factor),)
    for i, j in combinations(range(len(names)), 2):
        for a in (-1, 1):
            for b in (-1, 1):
                yield ((i, a), (j, b))


def predict(terms, values):
    return sum((Fraction(scale) * values[index] for index, scale in terms), Fraction())


def compile_primitive(draft):
    if set(draft) != {"scope", "examples", "probes"}:
        raise ValueError("expected a scope, aligned examples and fresh probes")
    scope = label(draft["scope"])
    examples, probes = draft["examples"], draft["probes"]
    if not isinstance(examples, list) or not 3 <= len(examples) <= 32 or not isinstance(probes, list) or not 2 <= len(probes) <= 12:
        raise ValueError("require 3-32 development examples and 2-12 independent probes")
    names = sorted(examples[0]["controls"])
    if not 1 <= len(names) <= 12 or not all(label(k) for k in names):
        raise ValueError("invalid input axes")
    def vector(row):
        if not isinstance(row, dict) or set(row) != set(names):
            raise ValueError("inconsistent model controls")
        return tuple(number(row[k]) for k in names)

    training = [vector(row["controls"]) for row in examples]
    if len(set(training)) != len(training):
        raise ValueError("duplicate training controls")
    for axis in range(len(names)):
        if not any([i for i in range(len(names)) if a[i] != b[i]] == [axis] for a, b in combinations(training, 2)):
            raise ValueError("missing independent variation for " + names[axis])
    methods = constructors()
    solid = "signed_depth_mm" in examples[0]
    keys = {"controls", "entities", "signed_depth_mm"} if solid else {"controls", "entities"}
    count = len(examples[0]["entities"])
    if not 1 <= count <= 64 or any(set(row) != keys or
            not isinstance(row["entities"], list) or len(row["entities"]) != count for row in examples):
        raise ValueError("unmatched sketch topology")
    candidates = {}
    for terms in expressions(names):
        column = tuple(predict(terms, values) for values in training)
        candidates.setdefault(column, []).append(terms)
    operations, used = [], set()
    for pos in range(count):
        entities = [row["entities"][pos] for row in examples]
        method = "Create" + label(entities[0]["kind"])
        fields = methods.get(method)
        if not fields or any(set(e) != {"kind", *fields} or e["kind"] != entities[0]["kind"] for e in entities):
            raise ValueError("unsupported or inconsistent API geometry")
        args = []
        for field in fields:
            column = tuple(number(e[field]) for e in entities)
            matches = candidates.get(column, [])
            if len(matches) != 1 or (field.startswith("Z") and matches[0]) or (field == "Radius" and min(column) <= 0):
                raise ValueError("unsupported or ambiguous planar operand " + field)
            args.append(matches[0])
            used.update(i for i, _ in matches[0])
        operations.append({"method": method, "args": args})
    if solid:
        depths = tuple(number(row["signed_depth_mm"]) for row in examples)
        matches = candidates.get(depths, [])
        if len(matches) != 1 or not all(depths) or len(set(depths)) < 2:
            raise ValueError("ambiguous or degenerate solid extent")
        extent = matches[0]
        used.update(i for i, _ in extent)
    if used != set(range(len(names))):
        raise ValueError("unused model control")
    program = dict(scope=scope, axes=names, operations=operations, api_sha256=API_PIN, training_sha256=digest(examples))
    if solid:
        program["signed_extent"] = extent
    cases, expected = [], []
    seen = set(training)
    for row in probes:
        if set(row) != {"controls", "measurement"}:
            raise ValueError("independent probe requires geometry measurements")
        values = vector(row["controls"])
        if values in seen:
            raise ValueError("probe repeats a known design")
        seen.add(values)
        for op in operations:
            for field, terms in zip(methods[op["method"]], op["args"], strict=True):
                value = predict(terms, values)
                if abs(value) > 10000 or (field == "Radius" and value <= 0):
                    raise ValueError("probe leaves the supported domain")
        m = row["measurement"]
        body = {}
        if solid:
            depth = predict(extent, values)
            if not 0 < abs(depth) <= 10000:
                raise ValueError("invalid predicted solid extent")
            m = dict(m)
            volume, center = m.pop("volume_mm3"), m.pop("body_center_mm")
            if (type(volume) not in (int, float) or not 0 < volume <= 4e12
                    or not isinstance(center, list) or len(center) != 3):
                raise ValueError("expected independent solid measurements")
            for value in center:
                number(value)
            body = dict(volume_mm3=volume, body_center_mm=center)
        if (set(m) != {"lengths_mm", "area_mm2", "center_mm", "regions"}
                or type(m["regions"]) is not int or not 1 <= m["regions"] <= 256
                or type(m["area_mm2"]) not in (float, int) or not 0 < m["area_mm2"] <= 4e8
                or not isinstance(m["lengths_mm"], list) or not 1 <= len(m["lengths_mm"]) <= 512
                or any(type(v) not in (int, float) or not 0 < v <= 1e5 for v in m["lengths_mm"])
                or not isinstance(m["center_mm"], list) or len(m["center_mm"]) != 3):
            raise ValueError("incomplete independent sketch measurement")
        for value in m["center_mm"]:
            number(value)
        cases.append([row["controls"][k] for k in names])
        expected.append({**m, **body, "lengths_mm": sorted(m["lengths_mm"])})
    if len({digest(m) for m in expected}) < 2:
        raise ValueError("probes need distinguishable measured geometry")
    return program, cases, expected


def native_source(program):
    # The only identifiers reaching source come from the pinned coordinate-only API inventory.
    methods = constructors()
    lines = []
    for op in program["operations"]:
        method = op["method"]
        if method not in methods or len(op["args"]) != len(methods[method]):
            raise ValueError("invalid generated signature")
        args = []
        for terms in op["args"]:
            if any(type(i) is not int or not 0 <= i < len(program["axes"]) or
                   type(k) not in (float, int) or k not in (-2,-1,-0.5,0.5,1,2) for i,k in terms):
                raise ValueError("invalid generated expression")
            expression = " + ".join(f"v[{i}] * {float(k)}" for i,k in terms) or "0.0"
            args.append(f"({expression}) * 0.001")
        lines.append(f'        Check((object)manager.{method}({", ".join(args)}) != null, "Build sketch entity");')
    template = Path(__file__).with_name("PrimitiveCollector.cs.in").read_text(encoding="utf-8")
    extent = "0.0"
    if "signed_extent" in program:
        extent = " + ".join(f"inputs[{int(i)}] * {float(scale)}" for i, scale in program["signed_extent"])
    template = template.replace("/* EXTENT */", extent)
    return template.replace("/* GENERATED */", "\n".join(lines)).replace("/* AXES */", str(len(program["axes"])))
