import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src")]
from Investigator.Storage import read, record, digest


def command(args, env, cwd):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, timeout=180)
    if result.returncode not in (0, 1, 2):
        raise RuntimeError(result.stderr.decode(errors="replace")[-1600:])
    return result


def exercise(work, helpers):
    sys.path.insert(0, str(helpers.parents[2]))
    from tests.CliResearch.CatalogueReplay.RepairTests import BuildCheckout, RepairEnv
    work.mkdir(parents=True)
    setup = subprocess.run([sys.executable, str(ROOT / "re/solidworks/CatalogueEvidence/OfflineReplayFixture.py"),
        str(work / "Capture"), "fresh_process", "--grouped"], capture_output=True, timeout=120)
    if setup.returncode:
        raise RuntimeError(setup.stderr.decode(errors="replace"))
    checkout = BuildCheckout(work, ROOT, CapturePriority=True)
    profile = work / "Profile.json"
    record(profile, {"image": "sha256:" + "a" * 64,
        "modules": ["src/convert/adapters/solidworks/Core/Extrusion/ReadEndMode.py"],
        "guidance": "independently authored queue protocol fixture", "max_calls": 1})
    env = {**RepairEnv(work, UseDocker=False), "KIT_CAPTURE_PRIORITY": "1",
           "KIT_CAPTURE_PRIORITY_READER_FAILURE": "1",
           "PYTHONPATH": os.pathsep.join([str(ROOT / "re/automation"), str(ROOT / "src"), str(ROOT / "Cli")]),
           "FIXTURE_PYTHON": sys.executable}
    env.pop("KIT_SOLIDWORKS_REPAIR_PROFILE", None)
    if os.name == "nt":
        binary = work / "Bin"
        shim = binary / "Provider.cs"
        shim.write_text('''using System; using System.Diagnostics; using System.IO;
class Provider { static int Main(string[] args) {
var own=Process.GetCurrentProcess().MainModule.FileName;
var script=Path.Combine(Path.GetDirectoryName(own),Path.GetFileNameWithoutExtension(own));
var info=new ProcessStartInfo(Environment.GetEnvironmentVariable("FIXTURE_PYTHON"));
info.UseShellExecute=false; info.Arguments="\\\""+script+"\\\"";
foreach(var arg in args) info.Arguments+=" \\\""+arg.Replace("\\\"","\\\\\\\"")+"\\\"";
using(var process=Process.Start(info)){process.WaitForExit();return process.ExitCode;}
} }''')
        for name in ("codex", "docker"):
            built = subprocess.run([str(Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"),
                "/nologo", "/out:" + str(binary / (name + ".exe")), str(shim)], capture_output=True, timeout=30)
            if built.returncode:
                raise RuntimeError(built.stdout.decode(errors="replace"))
    cli = [sys.executable, "-m", "KitCli", "run", "--root", str(checkout), "solidworks",
           "--directory", str(work / "Programme"), "--codex-repair", str(profile)]
    first = command([*cli, "--catalogue", "fixture", "--solidworks-host", str(work / "Host.json")], env, work)
    if first.returncode != 1:
        raise RuntimeError("actual exited native protocol worker did not retain its failure: " + first.stderr.decode(errors="replace")[-1000:])
    result = json.loads(first.stdout)
    if not result.get("capture_priority") or result["repairs"]["pending_snapshots"]:
        raise RuntimeError("normal default did not drain independent repair work")
    entries = list((work / "Programme/RepairQueue").glob("*.Result.json"))
    if len(entries) < 2 or any(read(path)["status"] == "blocked_by_prior_repair" for path in entries):
        raise RuntimeError("one blocked repair prevented another eligible sealed snapshot")
    receipts = {str(path): digest(path.read_bytes()) for path in (work / "Programme").glob("CatalogueChunk*Receipt.json")}
    before = (work / "Calls.log").read_bytes()
    repeated = command([*cli, "--resume"], env, work)
    if repeated.returncode != 1 or (work / "Calls.log").read_bytes() != before:
        raise RuntimeError("resume restarted unchanged exhausted native or quarantined repair work")
    if not all(digest(Path(path).read_bytes()) == pin for path, pin in receipts.items()):
        raise RuntimeError("worker recovery changed sealed history")
    trace = before.decode().splitlines()
    if trace.count("catalogue-child") != 2 or trace.count("codex") != 1 or trace.count("native-repair-overlap") != 1:
        raise RuntimeError("actual provider and resumed native worker did not overlap independently")
    settings = read(profile)
    record(profile, {**settings, "max_calls": 2})
    increased = command([*cli, "--resume"], env, work)
    after_increase = (work / "Calls.log").read_bytes()
    if after_increase.decode().splitlines().count("codex") != 2:
        raise RuntimeError("authorized budget increase did not admit exactly one newly eligible repair")
    command([*cli, "--resume"], env, work)
    if (work / "Calls.log").read_bytes() != after_increase:
        raise RuntimeError("unchanged increased budget restarted quarantined work")
    record(work / "Proof.json", {"status": "passed", "default_capture_priority": True,
        "actual_exited_worker_recovered": True, "slow_repair_overlap": True,
        "blocked_item_did_not_block_next": True, "unchanged_stalled_items_not_restarted": True,
        "authorized_budget_increase_reconsidered": True,
        "sealed_history_preserved": True, "native_protocol_children": 2, "cloud_calls": 0,
        "native_acceptance": "not_established"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--helpers", type=Path, required=True)
    args = parser.parse_args()
    exercise(args.directory.resolve(), args.helpers.resolve())
