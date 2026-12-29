# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as Sha256
from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

# process fixtures need the actual catalogue command rather than imported planning internals
KSourceRoot = FilePath(__file__).resolve().parents[4]


# representative taxonomy aliases expose executable and unsupported authoring routes together
def WriteCatalog(TmpPath: FilePath) -> FilePath:
    Families = {
        "family:sketchlines": ["corner-rectangle"],
        "family:sketchdimensions": ["linear-dimension", "diameter-dimension"],
        "family:sketchconics": ["circle"],
        "family:extrude": ["boss-base-extrude", "cut-extrude"],
        "family:fillet": ["constant-radius-fillet"],
    }
    Catalogue: dict[str, object] = {
        "schema_version": 1,
        "waves": [{"id": "alpha"}],
        "families": [
            {
                "id": Family,
                "wave": "alpha",
                "parent_id": None,
                "dependencies": [],
                "subfeatures": [
                    {"id": Family + ":" + Feature, "dependencies": [], "options": []}
                    for Feature in Features
                ],
            }
            for Family, Features in Families.items()
        ],
    }
    CatalogPath = TmpPath / "FeaturePlan.json"
    _ = CatalogPath.write_text(EncodeJson(Catalogue), encoding="utf-8")
    return CatalogPath


# actual subprocess invocation verifies argument handling destination preservation and emitted plans
def RunCatalog(TmpPath: FilePath, *Arguments: str | FilePath) -> tuple[int, str]:
    Result = RunProcess(
        [
            PythonExe,
            "-B",
            str(KSourceRoot / "re/automation/InferenceGrid/RunFeatureCatalogue.py"),
            "--solidworks-catalogue",
            str(WriteCatalog(TmpPath)),
            "--directory",
            str(TmpPath / "Run"),
            *map(str, Arguments),
        ],
        cwd=KSourceRoot,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    return Result.returncode, Result.stdout + Result.stderr


# discovery authoring must deduplicate aliases without consuming reserved recipe families
def CheckDiscovery(TmpPath: FilePath) -> None:
    ExitCode, Output = RunCatalog(TmpPath, "--author-samples", "--prepare-only")
    assert ExitCode == 0, Output
    PlanValue = DecodeJson((TmpPath / "Run/AuthoringPlan.json").read_bytes())
    assert len(PlanValue["samples"]) == 3
    assert {
        Selection["case"]["recipe"] for Selection in PlanValue["samples"].values()
    } == {
        "P01",
        "P03",
        "P04",
    }
    Features = PlanValue["features"]["solidworks"]
    assert (
        Features["family:sketchlines:corner-rectangle"]["samples"]
        == Features["family:sketchdimensions:linear-dimension"]["samples"]
    )
    assert Features["family:sketchconics:circle"] == {
        "status": "authoring_mode_unselected",
        "available_capture_modes": ["qualification"],
    }
    assert (
        Features["family:sketchdimensions:diameter-dimension"]
        == Features["family:sketchconics:circle"]
    )
    assert Features["family:fillet:constant-radius-fillet"] == {
        "status": "authoring_mode_unselected",
        "available_capture_modes": ["qualification"],
    }
    assert not (TmpPath / "Run/Store").exists()


# parameter grids must retain distinct cases and reject values before touching native applications
def CheckOverrides(TmpPath: FilePath) -> None:
    CasePath = TmpPath / "Cases.json"
    _ = CasePath.write_text(
        EncodeJson(
            {
                "schema_version": 1,
                "cases": [
                    {
                        "application": "solidworks",
                        "feature": "family:extrude:boss-base-extrude",
                        "parameters": {"width_mm": Width},
                        "options": {"direction": -1},
                    }
                    for Width in (43, 47)
                ],
            }
        ),
        encoding="utf-8",
    )
    ExitCode, Output = RunCatalog(
        TmpPath, "--author-samples", "--prepare-only", "--authoring-cases", CasePath
    )
    assert ExitCode == 0, Output
    PlanValue = DecodeJson((TmpPath / "Run/AuthoringPlan.json").read_bytes())
    assert len(PlanValue["samples"]) == 2
    assert {
        Selection["case"]["parameters"]["width_mm"]
        for Selection in PlanValue["samples"].values()
    } == {43, 47}
    assert all(
        Selection["case"]["options"]["direction"] == -1
        for Selection in PlanValue["samples"].values()
    )
    assert not (TmpPath / "Run/Store").exists()


# explicit evidence modes keep reserved authoring separate from ordinary discovery execution
def CheckReserved(TmpPath: FilePath) -> None:
    ExitCode, Output = RunCatalog(
        TmpPath, "--author-samples", "--prepare-only", "--capture-mode", "qualification"
    )
    assert ExitCode == 0, Output
    PlanValue = DecodeJson((TmpPath / "Run/AuthoringPlan.json").read_bytes())
    assert len(PlanValue["samples"]) == 2
    assert {Entry["case"]["recipe"] for Entry in PlanValue["samples"].values()} == {
        "P02",
        "fillet-constant",
    }


# text recipes must not be interpreted as executable native authoring instructions
def CheckRefusal(TmpPath: FilePath) -> None:
    CasePath = TmpPath / "Cases.json"
    _ = CasePath.write_text(
        EncodeJson(
            {
                "schema_version": 1,
                "cases": [
                    {
                        "application": "solidworks",
                        "feature": "family:fillet:constant-radius-fillet",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    ExitCode, Output = RunCatalog(
        TmpPath, "--author-samples", "--prepare-only", "--authoring-cases", CasePath
    )
    assert ExitCode == 1 and "no executable authoring recipe" in Output
    assert not (TmpPath / "Run").exists()


# paired training must preserve shared identities without publishing dispatchable samples
def CheckCommentPair(TmpPath: FilePath) -> None:
    Cases = KSourceRoot / "re/automation/InferenceGrid/Authoring/CommentCases.json"
    Arguments = ("--author-samples", "--authoring-cases", Cases)
    ExitCode, Output = RunCatalog(TmpPath, *Arguments, "--prepare-only")
    assert ExitCode == 0, Output
    Directory = TmpPath / "Run"
    Plan = DecodeJson((Directory / "AuthoringPlan.json").read_bytes())
    Pair = Plan["comment_pair"]
    assert Plan["samples"] == {} and Pair["execution_available"] is False
    assert not (Directory / "Store").exists()
    assert not (Directory / "AuthoringRun.json").exists()
    Intent = (Directory / "Intent.json").read_bytes()
    assert DecodeJson(Intent) == Pair["intent"]
    assert (
        Sha256(Intent).hexdigest()
        == Pair["intent_sha256"]
        == ("7d21c54dcdfa29bae2a73215d524cc252b6f65ff495553c1ca7f3b14b68beea8")
    )
    Empty, One = Pair["arms"]
    assert Empty["geometry"] == One["geometry"]
    assert Empty["geometry"]["analytical_expectation"] == {
        "bodies": 1,
        "volume_mm3": 8000,
        "centroid_mm": [20, 10, 5],
    }
    assert Empty["diagnostic_id"] != One["diagnostic_id"]
    assert Empty["comment_count"] == 0 and Empty["expected_entries"] == []
    assert One["comment_count"] == 1 and One["expected_entries"] == [
        {
            "feature_owner_id": Pair["intent"]["feature_owner_id"],
            "text": "KIT COMMENTS TRAINING 29",
        }
    ]
    assert not any(Pair["admission"]["allowed_by_mode"].values())


# neither executable nor reserved plans may consume the synthetic training pair
def CheckCommentRefusal(TmpPath: FilePath) -> None:
    Cases = KSourceRoot / "re/automation/InferenceGrid/Authoring/CommentCases.json"
    for Options in ((), ("--prepare-only", "--capture-mode", "holdout")):
        ExitCode, Output = RunCatalog(
            TmpPath, "--author-samples", "--authoring-cases", Cases, *Options
        )
        assert ExitCode == 1 and "catalogue run refused" in Output
        assert not (TmpPath / "Run").exists()
