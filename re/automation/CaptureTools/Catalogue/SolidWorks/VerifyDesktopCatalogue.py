# SPDX-License-Identifier: MIT
from hashlib import sha256
from math import isfinite,isclose
from pathlib import Path


def VerifyDesktopCatalogue(output,report,owners,natives):
    if len(owners)!=2 or len(natives)!=2:
        raise ValueError("desktop catalogue requires both owned phase witnesses")
    for phase,owner,native in zip(("first","second"),owners,natives,strict=True):
        life=owner["lifetime"]
        count=native["documents_at_stop"]
        documents=native["retained_documents"]
        if (owner.get("exit_method")!="owned_force_stop" or owner["phase"]!=phase
            or owner["owned_process_exit_observed"] is not True or owner["forced_owned_cleanup"] is not True
            or life["exit_observed"] is not True or life["forced_stop"] is not True or "failure" in life
            or life["pid"]!=owner["pid"] or life["created"]!=owner["created"] or life["phase"]!=phase
            or life["manifest_sha256"]!=owner["manifest_sha256"]
            or native["pid"]!=owner["pid"] or native["nonce"]!=life["nonce"] or native["phase"]!=phase
            or native["initial_documents"]!=0 or native["background_control"] is not True
            or native["normal_exit_requested"] is not False or native["cleanup_errors"]!=[]
            or native["exit_method"]!="owned_force_stop" or "failure" in native
            or type(count) is not int or count<1 or count>life["planned_retained_documents"] or len(documents)!=count
            or len({row["path"].casefold() for row in documents})!=count
            or any(not isfinite(life[key]) for key in ("started","attached","ended"))
            or not life["started"]<=life["attached"]<=life["ended"]):
            raise ValueError("desktop catalogue owned force-stop evidence differs")
        before,after=native["healthy_control_before"],native["healthy_control_after"]
        if (before["body_count"]<=0 or before["body_count"]!=after["body_count"]
            or before["native_sha256"]!=after["native_sha256"]
            or not isclose(before["volume_mm3"],after["volume_mm3"],rel_tol=1e-9,abs_tol=1e-6)
            or len(before["center_of_mass_mm"])!=3 or len(after["center_of_mass_mm"])!=3
            or any(not isclose(a,b,rel_tol=1e-9,abs_tol=1e-6) for a,b in zip(before["center_of_mass_mm"],after["center_of_mass_mm"],strict=True))):
            raise ValueError("desktop catalogue phase controls disagree")
        for row in documents:
            path=Path(row["path"])
            if not path.is_absolute() or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=row["sha256"]:
                raise ValueError("desktop catalogue retained document hash differs")
    first,second=[owner["lifetime"] for owner in owners]
    if (owners[0]["pid"]==owners[1]["pid"] or owners[0]["created"]>=owners[1]["created"]
        or first["ended"]>second["started"] or first["nonce"]==second["nonce"]
        or owners[0]["manifest_sha256"]!=owners[1]["manifest_sha256"]
        or report["authoring_process_id"]!=owners[0]["pid"] or report["reopen_process_id"]!=owners[1]["pid"]):
        raise ValueError("desktop catalogue lacks independent fresh-process verification")
    case=str((output/report["recipe_id"]/(report["recipe_id"]+"-solidworks-baseline-a.SLDPRT")).resolve())
    if case.casefold() not in {row["path"].casefold() for row in natives[0]["retained_documents"]}:
        raise ValueError("desktop catalogue authoring roster lacks this case")
    roster={row["path"].casefold() for row in natives[1]["retained_documents"]}
    for saved in report["saves"]:
        if str((output/report["recipe_id"]/saved["file"]).resolve()).casefold() not in roster:
            raise ValueError("desktop catalogue verification roster lacks a saved case file")
