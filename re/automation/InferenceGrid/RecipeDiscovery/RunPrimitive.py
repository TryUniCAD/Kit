# SPDX-License-Identifier: MIT
"""Compile offline, or consume an approved program pin on the exclusive native host."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src")]

from Corpus import git
from InferenceInputs import parse_metadata, read_file
from InferenceGrid.BuilderDevelopment.NativePlane.PlaneInputs import PlaneSourcePins
from InferenceGrid.BuilderDevelopment.NativePlane.RunPlaneCases import RunPlanePhase
from InferenceGrid.BuilderDevelopment.Verification.CheckSessions import CheckControls, CheckSessions
from InferenceGrid.BuilderDevelopment.Verification.FreezeExpectations import DefaultControl, VerifierPins
from InferenceGrid.BuilderDevelopment.Verification.ReportChecks import ReportChecks
from InferenceGrid.RecipeDiscovery.PrimitiveCompiler import compile_primitive, inventory, native_source
from InferenceGrid.RecipeDiscovery.PrimitiveGeometry import inspect_program
from Records import canonical, digest

PHASES = ("first", "second", "third")


def load(path):
    return parse_metadata(read_file(path, 1024 * 1024))


def pin(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular file")
    return sha256(path.read_bytes()).hexdigest()


def freeze(draft, build):
    program, cases, expected = compile_primitive(draft)
    geometry = inspect_program(program, cases, expected)
    source = native_source(program)
    revision, pins = PlaneSourcePins(ROOT)
    for name in ("RunPrimitive.py", "PrimitiveCompiler.py", "PrimitiveGeometry.py", "PrimitiveCollector.cs.in"):
        path = Path(__file__).with_name(name)
        relative = path.relative_to(ROOT).as_posix()
        if path.is_symlink() or path.read_bytes() != git(ROOT, "show", revision + ":" + relative):
            raise ValueError("primitive compiler differs from its revision")
        pins.append({"path": relative, "sha256": pin(path)})
    if not build.strip():
        raise ValueError("require the expected native build")
    return dict(program=program, geometry=geometry, inventory=inventory(), source_revision=revision, sources_sha256=digest(pins),
                application_build=build, controls=cases, expected=expected,
                candidate_sha256=sha256(source.encode()).hexdigest(), control=DefaultControl(),
                verifier=VerifierPins(), draft_sha256=digest(draft),
                tolerances={"relative": 1e-9, "linear_mm": 1e-6, "volume_mm3": 1e-6, "area_mm2": 1e-4}), source


def verify(plan, output):
    check = ReportChecks(plan)
    report = {"controls": {}, "phases": {}}
    for phase in PHASES:
        report["controls"][phase] = load(output / (phase + "-controls.json"))
        report["phases"][phase] = {k: load(output / f"{phase}-{k}.json") for k in ("native", "owner")}
    CheckSessions(check, report)
    CheckControls(check, report)
    archives, readings = [], []
    for index, expected in enumerate(plan["expected"]):
        archive = output / f"Probe{index}.SLDPRT"
        archive_pin = pin(archive)
        if archive_pin in archives or not archive.stat().st_size:
            raise ValueError("empty or repeated native archive")
        archives.append(archive_pin)
        for phase in PHASES:
            row = load(output / f"{phase}-{index}.json")
            readings.append(digest(row))
            key = f"{phase}.{index}"
            for field, value in (("pid", report["phases"][phase]["owner"]["pid"]),
                                 ("index", index), ("phase", phase), ("sha256", archive_pin)):
                check.Equal(row[field], value, key + "." + field)
            if phase == "first":
                save = row["save"]
                for field, value in (("file", archive.name), ("sha256", archive_pin),
                                     ("size_bytes", archive.stat().st_size), ("save_errors", 0), ("save_warnings", 0)):
                    check.Equal(save[field], value, key + ".save." + field)
            elif row["open_status"] not in ({"errors": 0, "warnings": 0}, {"errors": 0, "warnings": 2}):
                raise ValueError("unexpected reopen status")
            if "signed_extent" in plan["program"]:
                body = row["solid"]
                check.Near(body["volume_mm3"], expected["volume_mm3"], key + ".volume", "volume_mm3")
                check.Vector(body["body_center_mm"], expected["body_center_mm"], key + ".body_center")
                depth = abs(2 * plan["geometry"]["measurements"][index]["body_center_mm"][2])
                check.Near(body["depth_mm"], depth, key + ".depth")
            m = row["measurement"]
            for field, value in (("fully_defined", True), ("support_name", "Front Plane"),
                                 ("support_type", 4), ("region_count", expected["regions"])):
                check.Equal(m[field], value, key + "." + field)
            check.Vector(sorted(e["length_mm"] for e in m["entities"]), expected["lengths_mm"], key + ".lengths")
            check.Near(m["section_area_mm2"], expected["area_mm2"], key + ".area", "area_mm2")
            check.Vector(m["section_center_world_mm"], expected["center_mm"], key + ".center")
    return {**check.Result(), "plan_sha256": digest(plan), "archives": archives, "readings": readings,
            "sessions_sha256": digest(report), "native_acceptance": "not_established"}


def execute(draft, plan, source, output, host):
    if sys.platform != "win32" or output.is_relative_to(ROOT):
        raise ValueError("require an external output folder on the Windows owner host")
    if set(host) != {"executable", "interop_assembly", "executable_sha256", "interop_sha256", "constants_sha256"}:
        raise ValueError("require pinned host paths and hashes")
    executable, interop = Path(host["executable"]), Path(host["interop_assembly"])
    if not executable.is_absolute() or not interop.is_absolute():
        raise ValueError("require absolute host paths")
    control = ROOT / "re/solidworks/examples/.SLDPRT/example.SLDPRT"
    def check_inputs():
        for path, expected in ((executable, host["executable_sha256"]), (interop, host["interop_sha256"]),
                               (interop.with_name("SolidWorks.Interop.swconst.dll"), host["constants_sha256"]),
                               (control, plan["control"]["native_sha256"])):
            if pin(path) != expected:
                raise ValueError("native owner dependency changed")
    check_inputs()
    output.mkdir(parents=True)
    (output / "Plan.json").write_bytes(canonical(plan).encode())
    manifest = output / "Inputs.json"
    manifest.write_bytes(canonical({"controls": plan["controls"]}).encode())
    input_pin = pin(manifest)
    candidate = output / "CandidateProgram.cs"
    candidate.write_bytes(source.encode())
    for phase in PHASES:
        check_inputs()
        if pin(manifest) != input_pin or pin(candidate) != plan["candidate_sha256"]:
            raise ValueError("source or input changed before collection")
        RunPlanePhase(manifest, output, host, phase, plan["candidate_sha256"], primitive=True)
        if pin(manifest) != input_pin or pin(candidate) != plan["candidate_sha256"]:
            raise ValueError("source or input changed during collection")
    check_inputs()
    if freeze(draft, plan["application_build"])[0] != plan:
        raise ValueError("compiler or verifier changed during capture")
    result = verify(plan, output)
    (output / "Readback.json").write_bytes(canonical(result).encode())
    if not result["verified"]:
        raise ValueError("measurement mismatch, see Readback.json")


def main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument("--draft", type=Path, required=True)
    parser.add_argument("--build", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--owner-host", type=Path)
    parser.add_argument("--approved-plan")
    args = parser.parse_args()
    try:
        draft = load(args.draft)
        plan, source = freeze(draft, args.build)
        if args.owner_host is None and args.approved_plan is None:
            args.output.mkdir(parents=True)
            (args.output / "Plan.json").write_bytes(canonical(plan).encode())
            (args.output / "CandidateProgram.cs").write_bytes(source.encode())
        elif args.owner_host and args.approved_plan == digest(plan):
            execute(draft, plan, source, args.output.resolve(), load(args.owner_host))
        else:
            raise ValueError("owner execution requires the exact reviewed plan pin and host")
        print(canonical({"plan_sha256": digest(plan), "scope": plan["program"]["scope"],
                         "status": "measured" if args.owner_host else "compiled", "native_acceptance": "not_established"}))
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as error:
        parser.exit(1, f"primitive held: {error}\n")


if __name__ == "__main__":
    main()
