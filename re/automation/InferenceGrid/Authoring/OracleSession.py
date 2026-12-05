# SPDX-License-Identifier: MIT
from hashlib import sha256
from math import isfinite
from time import time

from CaptureTools.Catalogue.SolidWorks.CatalogueOracle import OracleWaitEnd
from Records import digest, read_record


def OracleSession(session, host, packet, configuration):
    paths = (session / "job.json", host, *(session / item["path"] for item in packet.get("inputs", {}).values()))
    if any(path.is_symlink() or path.is_junction() or path.resolve(strict=True) != path for path in paths):
        raise ValueError("catalogue session or host ownership changed")
    pins = [sha256(path.read_bytes()).hexdigest() for path in paths]
    if digest(read_record(host)) != digest(configuration):
        raise ValueError("catalogue host differs from its pinned worker configuration")
    if digest(read_record(session / "job.json")) != digest(packet):
        raise ValueError("catalogue session changed before oracle wait")
    for item in packet.get("inputs", {}).values():
        if sha256((session / item["path"]).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("catalogue session input changed before oracle wait")
    stop_at = packet["stop_at"]
    if type(stop_at) not in (int, float) or not isfinite(stop_at):
        raise ValueError("oracle wait requires the existing session stop deadline")

    def check():
        if time() >= stop_at - 3:
            raise OracleWaitEnd("catalogue oracle wait reached its session stop deadline")
        pause = session.parent.parent / "pauses.json"
        if pause.is_file() and "authoring-solidworks" in read_record(pause).get("pools", {}):
            raise OracleWaitEnd("catalogue oracle wait stopped because its authoring pool is paused")
        if (host.parent / "CataloguePause.json").is_file():
            raise OracleWaitEnd("catalogue oracle wait stopped because its programme is paused")
        if any(path.is_symlink() or path.is_junction() or path.resolve(strict=True) != path or sha256(path.read_bytes()).hexdigest() != pin for path, pin in zip(paths, pins, strict=True)):
            raise ValueError("catalogue session or host changed while awaiting its oracle")

    return check
