import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

from ParallelHost import RoutineHost
from VariantAcceptance import VariantAcceptance


def check():
    root = pathlib.Path(__file__).resolve().parents[4]
    with tempfile.TemporaryDirectory() as temporary:
        directory = pathlib.Path(temporary).resolve()
        source = directory / "Fresh.json"
        source.write_text(json.dumps(dict(
            verification_mode="fresh_process", executable=sys.executable,
            interop_assembly=sys.executable, desktop_workers=3, desktop_group_size=1,
            desktop_schedule="staggered", desktop_oracle_wait_seconds=1800)))
        original = source.read_bytes()
        selected = dict(path=str(source), sha256=hashlib.sha256(original).hexdigest())
        host, record = RoutineHost(directory, selected)
        assert RoutineHost(directory, selected) == (host, record)
        assert hashlib.sha256(host.read_bytes()).hexdigest() == record["sha256"]
        assert source.read_bytes() == original
        config = json.loads(host.read_bytes())
        assert config["routine_owner"] == "batch" and config["verification_mode"] == "document_reopen"
        assert not any(key.startswith("desktop_") for key in config)
        command = [sys.executable, "-B", str(root / "re/automation/InferenceGrid/RunFeatureCatalogue.py"),
                   "--batch-format", "solidworks", "--catalogue", str(root / "re/solidworks/PlannerCatalog/Sources/FeaturePlan.json"),
                   "--author-samples", "--capture-mode", "discovery", "--prepare-only"]
        for name, path in (("Routine", host), ("Fresh", source)):
            run = directory / name
            subprocess.run([*command, "--directory", str(run), "--solidworks-host", str(path)], cwd=root, check=True,
                           stdout=subprocess.DEVNULL)
            plan = json.loads((run / "AuthoringPlan.json").read_bytes())
            if name == "Routine":
                assert plan["solidworks_verification_mode"] == "document_reopen" and plan["solidworks_batch_size"] == 1
            else:
                assert plan.get("solidworks_verification_mode", "fresh_process") == "fresh_process"
            assert not (run / "NativeAttempts").exists()
        gate = VariantAcceptance()
        cases = [dict(case=dict(recipe="P03", sample=i), verification_mode="document_reopen") for i in range(3)]
        gate.observe(dict(cases=cases, source="test", report="routine", job="capture"))
        assert not gate.table() and not gate.canary("test", ["P03"], cases, {})["accepted"]
        print("passed generated-host pin, routine and fresh cohort CLI preparation, and routine evidence exclusion")


if __name__ == "__main__":
    check()
