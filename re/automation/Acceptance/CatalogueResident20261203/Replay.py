import hashlib
import json
from pathlib import Path, PureWindowsPath
import shutil
import subprocess
import sys

root, original, output = (Path(arg).resolve() for arg in sys.argv[1:])
output.mkdir()
sys.path[:0] = [str(root / "re/automation"), str(root / "src")]
from InferenceGrid.Authoring.DecodeCapture import DecodeCapture
from InferenceGrid.Authoring.ReadNative import ReadBundle
from InferenceGrid.CatalogueBatch import RunSupervisor
from Ledger import Ledger
from Records import digest
from Sessions import write_private

revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
load = lambda file: json.loads(file.read_bytes())
sha = lambda content: hashlib.sha256(content).hexdigest()

store = output / "Store"
shutil.copytree(original / "Store", store, ignore=shutil.ignore_patterns("supervisor.lock"))
plan = original / "AuthoringPlan.json"
shutil.copy2(plan, output / plan.name)
prior = load(original / "SolidworksReaderSession.json")
assert revision != prior["sdk_revision"]

config = load(original / "Supervisor.json")
original_registry = original / PureWindowsPath(config["registry"]).name
assert original_registry.is_file(), original_registry
registry = load(original_registry)
decoder = registry["runners"]["catalogue.decode"]
decoder_script = root / "re/automation/InferenceGrid/Authoring/DecodeWorker.py"
assert decoder_script.is_file(), decoder_script
decoder["argv"] = [sys.executable, "-B", str(decoder_script), "{session}"]
decoder["result_schema"] = str(output / "AuthorResultSchema.json")
shutil.copy2(original / "AuthorResultSchema.json", decoder["result_schema"])
registry_path = output / "Registry.json"
write_private(registry_path, {"runners": {"catalogue.decode": decoder}})
config.update(state=str(output / "State"), registry=str(registry_path))
config["pools"] = {"inference": config["pools"]["inference"]}
config["resources"] = {}
config["controller"]["store"] = str(store)
module = config["controller"].get("module")
if module is not None and (Path(module).is_absolute() or PureWindowsPath(module).is_absolute()):
    current_module = root / "re/automation" / PureWindowsPath(module).name
    assert current_module.is_file(), current_module
    config["controller"]["module"] = str(current_module)
config_path = output / "Supervisor.json"
write_private(config_path, config)


def object_data(ledger, key):
    content = ledger.objects.path(key).read_bytes()
    assert sha(content) == key
    return content


def job_rows(ledger):
    return {row["id"]: dict(row) for row in ledger.db.execute(
        "SELECT id,kind,state,definition,snapshot,receipt,result FROM jobs")}


with Ledger(store) as ledger:
    before = job_rows(ledger)
    assert all(record["state"] == "completed" for record in before.values())
    captures = {key: record for key, record in before.items() if record["kind"].startswith("capture.")}
    assert len(captures) == 1
    specs = []
    matches = {}
    for key, record in before.items():
        if record["kind"] != "catalogue.decode":
            continue
        spec = json.loads(record["definition"])
        assert spec["tool_version"] == prior["sdk_revision"]
        spec.update(id="catalogue-decode:" + digest([key, revision]), tool_version=revision)
        matches[spec["id"]] = key
        specs.append(spec)
    assert len(specs) == 8
    assert ledger.submit_many(specs)["submitted"] == 8

failure = RunSupervisor(output, root, config_path, 120, "Authoring", Reserve=0)
assert failure is None, failure
reader = load(output / "SolidworksReaderSession.json")
assert reader["sdk_revision"] == revision and reader["reader_initializations"] == 1
assert reader["returncode"] == 0 and reader["requests"] == 8 and not reader["failures"]
assert reader["memory_failure"] is None and reader["reader_peak_memory_bytes"] > 0
assert reader["resident_reserved_memory_mib"] == 1024

checks = []
with Ledger(store) as ledger:
    after = job_rows(ledger)
    assert len(after) - len(before) == 8
    assert all(after[key] == row for key, row in before.items())
    for key, old in sorted(matches.items()):
        record, baseline = after[key], before[old]
        assert record["state"] == "completed" and record["receipt"]
        old_snapshot, current_snapshot = (json.loads(row["snapshot"]) for row in (baseline, record))
        assert old_snapshot["dependencies"] == current_snapshot["dependencies"]
        assert old_snapshot["inputs"] == current_snapshot["inputs"]
        capture_id, capture_binding = next(iter(current_snapshot["dependencies"].items()))
        assert capture_binding == {field: captures[capture_id][field] for field in ("receipt","result")}
        capture = json.loads(object_data(ledger, capture_binding["result"]))
        bundle_input = current_snapshot["inputs"]["bundle"]
        role = bundle_input["binding"]["artifact"]
        assert capture["output_artifacts"][role]["sha256"] == bundle_input["sha256"]
        bundle = ReadBundle(object_data(ledger, bundle_input["sha256"]), capture["result"]["records"]["bundles"][role])
        old_records, records = (json.loads(object_data(ledger, row["result"]))["result"]["records"] for row in (baseline,record))
        identity = records["reader_session"]
        assert (identity["pid"],identity["reader_initializations"],identity["sdk_revision"]) == (reader["pid"],1,revision)
        assert records["samples"] == old_records["samples"]
        expected = [DecodeCapture(content, "solidworks", name)[0] for name, content in sorted(bundle.items())]
        assert records["samples"] == expected
        assert all(sample["status"] == "unresolved" for sample in records["samples"])
        assert {sample["file"]: sample["source_sha256"] for sample in records["samples"]} == {name:sha(content) for name,content in bundle.items()}
        checks.append({"job":key,"prior_job":old,"receipt":record["receipt"],"result_sha256":record["result"],"bundle_sha256":bundle_input["sha256"],"archives":len(bundle),"reader":identity})
    assert len({check["reader"]["request_id"] for check in checks}) == len(checks) == 8
    assert sum(check["archives"] for check in checks) == 70

receipt = {
    "native_input_revision": prior["sdk_revision"],
    "current_decode_revision": revision,
    "scope": "current controller and resident reader replay of previously accepted native input bundles",
    "native_application_launched": False,
    "existing_jobs_preserved": len(before),
    "reader": reader,
    "decode_jobs": checks,
    "archives": 70,
    "prior_decode_record_parity": True,
    "ordinary_sdk_parity": True,
    "portable_complete": False,
}
write_private(output / "ReplayAcceptance.json", receipt)
print(json.dumps({"decode_jobs":len(checks),"archives":receipt["archives"],"pid":reader["pid"],"exit":reader["returncode"],"revision":revision}))
