"""Prepare and measure the parts listed in PartWriterRequests.json.

``prepare`` generates the requested parts offline with the compressor of the running Python and
stops when a file differs from its request. ``plan`` counts the SOLIDWORKS sessions. ``run`` needs
an idle, licensed SOLIDWORKS. It keeps one healthy control before and one after the batch, and
opens every part and every saved edit in a fresh owned process.
"""

from argparse import ArgumentParser
from contextlib import closing
from io import BytesIO
import json
from math import acos, isclose, pi, prod, sqrt
from pathlib import Path
import subprocess
import sys
import time
from zlib import ZLIB_RUNTIME_VERSION

import CheckChamferWriter as Chamfer
import CheckCircleWriter as Circle
import CheckEllipseWriter as Ellipse
import CheckShellWriter as Shell
import CheckSizedWriter as Sized
import CheckSweepWriter as Sweep
import CheckThroughCutWriter as Cut
from CheckCircleWriter import FORMAT, ROOT, demand, digest

sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "re/automation/ApplicationWorkers")]

from convert import open_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Solidworks.PlainWriting.ReversePrep.MakePrepDoc import MakePrepDoc
from tests.Convert.Solidworks.PlainWriting.ReversePrep.ReadPrepCases import ReadPrepCases

REQUESTS = ROOT / "re/solidworks/measurements/2026/PartWriterRequests.json"
BUILD = "34.5.2"
# the measurement tool raises every driving size by this factor
EDIT = 1.1


def make_ellipse(slot):
    *_, locator, epoch = Ellipse.case_input(slot)
    return Ellipse.generate(Ellipse.MakeEllipseDoc(slot), locator, epoch)


def make_line(slot):
    case = ReadPrepCases()[slot]
    options = WriteOptions(values={"final_destination": rf"C:\KitReverseResearch\{case.NameValue}.SLDPRT"})
    return PrepareNative(MakePrepDoc(case), BytesIO(), 1795737600, options).BytesValue


def circle_volume(slot, size, depth):
    return pi * (size / 2 if Circle.CASES[slot][4] else size) ** 2 * depth


def ellipse_volume(slot, depth):
    return pi * prod(Ellipse.KEllipseCases[slot][3]) * depth


def sized_volume(slot, width, height, depth=None):
    return width * height * (width / 2 if depth is None else depth)


def cut_volume(slot, first, second):
    case = Cut.KCutCases[slot]
    x, y, radius = case.CircleValue
    areas = []
    for stock in case.StocksValue:
        left, bottom, right, top = stock.CornersValue
        areas.append((right - left) * (top - bottom))
    left, bottom, right, top = case.StocksValue[0].CornersValue
    # at most one side crosses the circle so the removed area is one circular segment
    outside = min(radius, max(-radius, left - x, x - right, bottom - y, y - top))
    removed = radius ** 2 * acos(outside / radius) - outside * sqrt(radius ** 2 - outside ** 2)
    return (areas[0] - removed) * first + areas[1] * second


def chamfer_volume(slot, depth, first, second=None):
    case = Chamfer.KChmfCases[slot]
    left, bottom, right, top = case.CornersValue
    corner = first * (first if second is None else second) / 2
    edge = case.PicksValue[0]
    if edge[0] in (left, right) and edge[1] in (bottom, top):
        return ((right - left) * (top - bottom) - corner) * depth
    length = right - left if edge[1] in (bottom, top) else top - bottom
    return (right - left) * (top - bottom) * depth - corner * length


def sweep_volume(slot, diameter, radius):
    return pi * (diameter / 2) ** 2 * radius * pi / 2


def shell_volume(slot, depth, wall):
    left, bottom, right, top = Shell.KShellCases[slot].CornersValue
    width, height = right - left, top - bottom
    return width * height * depth - (width - 2 * wall) * (height - 2 * wall) * (depth - wall)


def line_volume(slot, depth):
    case = ReadPrepCases()[slot]
    return case.VolumeMm * depth / case.DepthMm


FAMILIES = {
    "circle": (lambda slot: Circle.generate(Circle.MakeCircleDoc(*Circle.CASES[slot]), Circle.CASES[slot][0]), circle_volume),
    "ellipse": (make_ellipse, ellipse_volume),
    "sized": (lambda slot: Sized.generate(Sized.MakeEqDoc(*Sized.KSizedCases[slot]), Sized.KSizedCases[slot][0]), sized_volume),
    "through-cut": (lambda slot: Cut.generate(Cut.MakeCutDoc(Cut.KCutCases[slot]), Cut.KCutCases[slot]), cut_volume),
    "chamfer": (lambda slot: Chamfer.generate(Chamfer.MakeChmfDoc(Chamfer.KChmfCases[slot]), Chamfer.KChmfCases[slot]), chamfer_volume),
    "sweep": (lambda slot: Sweep.generate(Sweep.MakeSweepDoc(Sweep.KSweepCases[slot]), Sweep.KSweepCases[slot]), sweep_volume),
    "shell": (lambda slot: Shell.generate(Shell.MakeShellDoc(Shell.KShellCases[slot]), Shell.KShellCases[slot]), shell_volume),
    "line-boss": (make_line, line_volume),
}


def requested():
    rows = json.loads(REQUESTS.read_bytes())["generated_files"]
    return [{**row, **file} for row in rows for file in row["files"]]


def describe(row, payload):
    """Return the driving sizes and the volumes that follow from the design before any measurement."""
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    owners = {item.id: item.name for item in (*model.sketches, *model.feature_timeline)}
    sizes = {f"{item.name}@{owners[item.owner_id]}": item.value.value for item in model.parameters
             if item.value.unit == "mm" and item.expression is None}
    volume = FAMILIES[row["family"]][1]
    density = [item.value.value for item in model.parameters if item.name == "Density"]
    return {
        "sizes_mm": sizes, "bodies": len(model.bodies), "density_kg_m3": density[0] if density else None,
        "volume_mm3": volume(row["slot"], *sizes.values()),
        "edited_volume_mm3": {name: volume(row["slot"], *(value * EDIT if key == name else value for key, value in sizes.items()))
                              for name in sizes},
    }


def prepare(args):
    folder = args.packet / ZLIB_RUNTIME_VERSION
    folder.mkdir(parents=True)
    rows = []
    for row in requested():
        if row["compressor"] != ZLIB_RUNTIME_VERSION:
            continue
        payload = FAMILIES[row["family"]][0](row["slot"])
        demand((len(payload), digest(payload)) == (row["bytes"], row["sha256"]), f"{row['id']}: the generated file differs from its request")
        name = f"{row['id']}.SLDPRT"
        (folder / name).write_bytes(payload)
        rows.append({"id": row["id"], "file": name, "sha256": row["sha256"], "priority": row["priority"], "expected": describe(row, payload)})
    demand(rows, f"no request uses compressor {ZLIB_RUNTIME_VERSION}")
    (folder / "Packet.json").write_text(json.dumps({"compressor": ZLIB_RUNTIME_VERSION, "cases": rows}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"compressor": ZLIB_RUNTIME_VERSION, "files": len(rows), "folder": str(folder)}))


def packet_cases(args):
    """Return the prepared cases by priority after a check against the committed requests."""
    allowed = {(row["compressor"], row["id"]): row["sha256"] for row in requested()}
    cases, found = [], set()
    for path in sorted(args.packet.glob("*/Packet.json")):
        packet = json.loads(path.read_bytes())
        for case in packet["cases"]:
            key = packet["compressor"], case["id"]
            source = path.parent / case["file"]
            demand(allowed.get(key) == case["sha256"] == digest(source.read_bytes()), f"{key}: the prepared file is not the requested file")
            found.add(key)
            if not args.only or case["id"] in args.only:
                cases.append({**case, "compressor": packet["compressor"], "source": source})
    demand(cases and (args.only or found == allowed.keys()), f"files are missing from the packet: {sorted(allowed.keys() - found)}")
    demand(set(args.only or ()) <= {case["id"] for case in cases}, "an unknown request was selected")
    return sorted(cases, key=lambda case: (case["priority"], case["id"], case["compressor"]))


def sessions(cases):
    return 2 + sum(1 + len(case["expected"]["sizes_mm"]) for case in cases)


def close(left, right, limit=1e-9):
    return isclose(left, right, rel_tol=limit, abs_tol=1e-9)


def check_state(state, expected, volume, sizes):
    bodies = state["bodies"]
    demand(len(bodies) == expected["bodies"], f"{len(bodies)} bodies instead of {expected['bodies']}")
    measured = sum(body["volume_mm3"] for body in bodies)
    # SOLIDWORKS approximates an ellipse, and its measured volume differs from the exact one by 2e-7
    demand(close(measured, volume, 1e-6), f"volume {measured} mm3 instead of {volume}")
    actual = {row["name"]: row["value"] * 1000 for row in state["parameters"] if row["driving"] and row["unit"] == "m"}
    demand(all(name in actual and close(actual[name], value) for name, value in sizes.items()), f"driving sizes differ: {actual}")
    density = expected["density_kg_m3"]
    demand(density is None or close(state["density_kg_m3"], density), f"density is {state['density_kg_m3']} instead of {density}")


def run(args):
    from ApplicationWorkers.SolidWorksAvailability import HoldMutex, IsSolidWorksRunning, OracleMutex
    from NativeAcceptance.Availability import ApiStatus
    from NativeAcceptance.CompareDocument import SameValues
    from NativeAcceptance.Records import WriteJson
    from NativeAcceptance.VerifyBatch import CheckMeasurement, HealthyControl, MeasureFile, ReadControl, Revision

    cases = packet_cases(args)
    availability = ApiStatus("solidworks")
    demand(availability["status"] == "available", availability.get("action"))
    with HoldMutex(OracleMutex) as held:
        demand(held and not IsSolidWorksRunning(), "SOLIDWORKS is in use; pause the capture pool and wait until no SLDWORKS process runs")
    args.output.mkdir(parents=True)
    control = ReadControl(ROOT, "solidworks")
    processes = []
    report = {"schema": "kit.sw2026.part-writer-native-batch.v1", "source_revision": Revision(ROOT),
              "requests_sha256": digest(REQUESTS.read_bytes()), "planned_sessions": sessions(cases),
              "started": time.time(), "passed": False, "controls": {}, "cases": []}

    def measure(name, payload, role):
        """Yield the work folder and one measurement, and keep the raw response in the output."""
        with closing(MeasureFile("solidworks", availability, payload, ".SLDPRT", role)) as measurement:
            work, result = next(measurement)
            WriteJson(args.output / f"{name}.json", result)
            if result["status"] == "unavailable":
                raise RuntimeError(result["error"])
            demand(CheckMeasurement(result), result.get("error", "open, rebuild or feature health failed"))
            demand(result["build"] == BUILD, f"build {result['build']} is not {BUILD}")
            demand(result["pid"] not in processes[-1:], "SOLIDWORKS did not start a fresh process")
            processes.append(result["pid"])
            yield work, result

    def check_control(name):
        with closing(measure(name, control, "control")) as measurement:
            demand(HealthyControl(next(measurement)[1]), "the healthy control changed")
        report["controls"][name] = "healthy"

    def check_case(label, case, row):
        expected = case["expected"]
        sizes = expected["sizes_mm"]
        saved = {}
        with closing(measure(label, case["source"].read_bytes(), "candidate")) as measurement:
            work, result = next(measurement)
            for name in ("opened", "rebuilt"):
                check_state(result[name], expected, expected["volume_mm3"], sizes)
            edits = {edit["parameter"]: edit for edit in result["edits"]}
            demand(edits.keys() == sizes.keys(), f"edited sizes differ: {sorted(edits)}")
            for name, edit in edits.items():
                check_state(edit["measured"], expected, expected["edited_volume_mm3"][name], {**sizes, name: sizes[name] * EDIT})
                demand(SameValues(edit["restored"], result["rebuilt"]), f"{name}: the part did not return to its first state")
                saved[name] = (work / edit["saved"]).read_bytes()
        row["bodies"] = result["rebuilt"]["bodies"]
        for index, (name, payload) in enumerate(saved.items()):
            with closing(measure(f"{label}-reopen-{index}", payload, "control")) as measurement:
                reopened = next(measurement)[1]["rebuilt"]
            demand(SameValues(reopened, edits[name]["measured"]), f"{name}: the saved edit differs after a fresh reopen")
        row["edits"] = {name: digest(payload) for name, payload in saved.items()}

    try:
        check_control("control-before")
        for index, case in enumerate(cases):
            row = {key: case[key] for key in ("id", "compressor", "sha256")}
            report["cases"].append(row)
            try:
                check_case(f"{index:02}-{case['id']}", case, row)
                row["status"] = "passed"
            except (AssertionError, ValueError, KeyError) as error:
                row.update(status="failed", error=str(error)[:2048])
            WriteJson(args.output / "Result.json", report)
            print(f"{index + 1}/{len(cases)} {case['id']} {row['status']}", flush=True)
        check_control("control-after")
        report["passed"] = all(row["status"] == "passed" for row in report["cases"])
    except (AssertionError, ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        report["error"] = f"{type(error).__name__}: {error}"[:2048]
    finally:
        report.update(sessions=len(processes), seconds=time.time() - report["started"],
                      batch_valid=len(report["controls"]) == 2 and "error" not in report)
        WriteJson(args.output / "Result.json", report)
    print(json.dumps({key: report.get(key) for key in ("passed", "batch_valid", "sessions", "seconds", "error")}))
    return 0 if report["passed"] else 1


def plan(args):
    cases = packet_cases(args)
    print(json.dumps({"files": len(cases), "sessions": sessions(cases),
                      "cases": [{"id": case["id"], "compressor": case["compressor"], "sessions": sessions([case]) - 2,
                                 **case["expected"]} for case in cases]}, indent=2))


def main():
    parser = ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for name, action in (("prepare", prepare), ("plan", plan), ("run", run)):
        command = commands.add_parser(name)
        command.set_defaults(action=action)
        command.add_argument("--packet", type=Path, required=True, help="folder for the generated parts")
        if name != "prepare":
            command.add_argument("--only", action="append", help="measure one request id; repeat for more")
        if name == "run":
            command.add_argument("--output", type=Path, required=True, help="new folder for the results")
    args = parser.parse_args()
    return args.action(args)


if __name__ == "__main__":
    sys.exit(main())
