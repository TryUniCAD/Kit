import argparse
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    output = args.output.resolve(strict=True)
    sys.path.insert(0, str(root / "re/automation"))

    from CatalogueReader.Budget import ReaderBudget
    from CatalogueReader.Service import CatalogueReader
    from Pilot.PilotConfig import PilotConfig
    from Sessions import write_private
    from SolidworksReadClient import SolidworksReadClient
    from Supervisor import read_config

    config, registry, _ = PilotConfig(output, root, 1)
    saved_config = config.read_bytes()
    saved_registry = registry.read_bytes()
    write_private(output / "CataloguePlan.json", {"catalogues": {"solidworks": {}}})
    base = read_config(config)["reserved_memory_mib"]
    with CatalogueReader(output, root, config, reserve=17) as reader:
        reserved = read_config(reader.config)["reserved_memory_mib"]
        added = reader.reserved_memory
        ready = reader.client.ready
        peak = reader.budget.peak
        assert reader.config != config and reserved == 17 + added
        assert base != 17 and added == 768 and peak > 0
    stop = json.loads((output / "SolidworksReaderSession.json").read_bytes())
    assert stop["pid"] == ready["pid"] and stop["reader_initializations"] == 1
    assert stop["returncode"] == 0 and stop["memory_failure"] is None
    assert stop["resident_reserved_memory_mib"] == added

    too_large = CatalogueReader(output, root, config, reserve=1048576)
    try:
        with too_large:
            raise AssertionError("out of range reserve was accepted")
    except ValueError as error:
        assert "reserved memory must be set" in str(error)
        assert too_large.client is None

    client = SolidworksReadClient(root, inference_root=reader.scope, timeout=60)
    budget = ReaderBudget(client, {"inference.rescan": 0})

    def observe():
        assert client.process is not None and client.ready is None
        budget.start()

    client.on_process = observe
    client.on_close = budget.close
    try:
        with client:
            raise AssertionError("resident reader reached ready without a valid memory budget")
    except (OSError, ValueError) as error:
        reason = budget.failure or str(error)
        assert "memory limit" in reason, reason
        assert client.ready is None and client.returncode not in (0, None)
    assert config.read_bytes() == saved_config and registry.read_bytes() == saved_registry
    print(json.dumps({
        "pid": ready["pid"],
        "peak_bytes": peak,
        "combined_reserve_mib": reserved,
        "normal_exit": stop["returncode"],
        "startup_refusal_exit": client.returncode,
        "overflow_refused": True,
        "saved_files_unchanged": True,
    }))


if __name__ == "__main__":
    main()
