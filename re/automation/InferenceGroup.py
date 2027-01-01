# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


import math
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from threading import BrokenBarrierError
from time import time

from InferenceSession import check_session, read_packet

_first_rescan = None


def initialize_worker(barrier, stop_at):
    global _first_rescan
    _first_rescan = barrier, stop_at


def await_rescan_peers():
    global _first_rescan
    if _first_rescan is None:
        return
    barrier, stop_at = _first_rescan
    remaining = stop_at - time()
    if remaining <= 0:
        barrier.abort()
    barrier.wait(timeout=remaining)
    _first_rescan = None


def group_members(session, kind):
    single = session / "job.json"
    if single.exists() or single.is_symlink():
        raise ValueError(
            "inference session cannot contain both group and job manifests"
        )
    group = read_packet(session / "group.json")
    if (
        set(group) != {"group_session_version", "session", "pool", "members", "stop_at"}
        or type(group["group_session_version"]) is not int
        or group["group_session_version"] != 1
        or group["session"] != session.name
        or not isinstance(group["pool"], str)
        or not group["pool"]
        or type(group["stop_at"]) not in (int, float)
        or not math.isfinite(group["stop_at"])
    ):
        raise ValueError("inference group does not match protocol 1")
    names = group["members"]
    if (
        not isinstance(names, list)
        or not 2 <= len(names) <= 20
        or names != [f"jobs/{index:02d}/job.json" for index in range(len(names))]
    ):
        raise ValueError("inference group requires 2–20 ordered private members")

    members, identities, versions = [], set(), set()
    for name in names:
        path = session / name
        if path.resolve() != path:
            raise ValueError("inference group member path is aliased")
        packet = read_packet(path)
        job = packet["job"]
        if (
            packet["session"] != group["session"]
            or packet["pool"] != group["pool"]
            or packet["stop_at"] != group["stop_at"]
            or job["kind"] != kind
            or job["id"] in identities
        ):
            raise ValueError(
                "inference group membership differs from its private claims"
            )
        identities.add(job["id"])
        versions.add((job["rule_version"], job["tool_version"]))
        members.append((path.parent, packet))
    if len(versions) != 1:
        raise ValueError("inference rescan groups must share rule and tool revisions")
    return members, group["stop_at"]


def execute_member(worker, directory, packet):
    if time() >= packet["stop_at"]:
        raise TimeoutError("rescan group deadline expired")
    try:
        worker(directory, *check_session(packet))
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError) as error:
        return f"{directory.name}: inference rescan refused: {str(error)[:512]}\n"
    finally:
        # A refused or no-longer-affected first member never reaches the SDK.
        if _first_rescan is not None and not _first_rescan[0].broken:
            await_rescan_peers()
    return None


def run_rescans(session, kind, worker, parallel=1):
    members, stop_at = group_members(session, kind)
    if parallel == 1:
        for directory, packet in members:
            error = execute_member(worker, directory, packet)
            if error is not None:
                sys.stderr.write(error)
        return
    context = get_context("spawn")
    width = min(parallel, len(members))
    with ProcessPoolExecutor(
        max_workers=width,
        mp_context=context,
        initializer=initialize_worker,
        initargs=(context.Barrier(width), stop_at),
    ) as pool:
        futures = [pool.submit(execute_member, worker, directory, packet) for directory, packet in members]
        for future in futures:
            try:
                error = future.result()
            except BrokenBarrierError as error:
                raise TimeoutError("parallel rescans missed the group deadline") from error
            if error is not None:
                sys.stderr.write(error)
