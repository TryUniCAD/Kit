from pathlib import Path

from Sessions import read_bounded, write_private
from Supervisor import read_config


def uses_solidworks(directory):
    catalogue = directory / "CataloguePlan.json"
    if catalogue.is_file():
        return "solidworks" in read_bounded(catalogue, 32 * 1024 * 1024)["catalogues"]
    authoring = directory / "AuthoringPlan.json"
    return authoring.is_file() and any(
        sample["application"] == "solidworks"
        for sample in read_bounded(authoring, 32 * 1024 * 1024)["samples"].values()
    )


def configure_reader(config_path, directory):
    config = read_config(config_path)
    registry = read_bounded(config["registry"], 16 * 1024 * 1024)
    selected = 0
    limits = {}
    for kind in ("inference.rescan", "catalogue.decode"):
        if kind not in registry["runners"]:
            continue
        entry = registry["runners"][kind]
        script = "InferenceRunner.py" if kind == "inference.rescan" else "DecodeWorker.py"
        if not any(Path(argument).name == script for argument in entry["argv"]):
            raise ValueError("resident catalogue registry requires its fixed decoder entry point")
        entry["argv"].extend(("--resident-directory", str(directory)))
        limits[kind] = entry["max_memory_mib"]
        selected += 1
    if not selected:
        raise ValueError("catalogue registry has no resident decoder runner")
    registry_path = directory / "Registry.json"
    write_private(registry_path, registry)
    value = read_bounded(config_path)
    value.update(state=str(config["state"]), registry=str(registry_path), controller=config["controller"])
    target = directory / "Supervisor.json"
    write_private(target, value)
    return target, config["state"] / "sessions", limits
