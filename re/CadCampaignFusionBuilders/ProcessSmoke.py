# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

import argparse
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
import subprocess
import sys


def MainSmoke():
    Parser = argparse.ArgumentParser()
    Parser.add_argument("--directory", required=True, type=Path)
    Arguments = Parser.parse_args()
    Root = Path(__file__).resolve().parents[2]
    Output = Arguments.directory.resolve()
    if Output.exists() or Output.is_relative_to(Root):
        raise ValueError("choose an unused external evidence directory")
    Output.mkdir(mode=0o700)
    Cases = Path(__file__).resolve().parent / "Cases"
    Runs = []
    Scenarios = [
        ("Discovery", "discovery", "baseline", 0, 6),
        ("Qualification", "qualification", "three-values", 0, 6),
        ("Holdout", "holdout", "three-values", 0, 3),
        ("UnsupportedVariant", "discovery", "baseline", 1, None),
        ("WrongMode", "holdout", "baseline", 1, None),
        ("FractionalCount", "qualification", "baseline", 1, None),
        ("ChangedProgram", "discovery", "baseline", 1, None),
        ("Discovery", "discovery", "three-values", 1, None),
    ]
    for Index, (Name, Mode, Grid, ExpectedCode, ExpectedSamples) in enumerate(
        Scenarios
    ):
        Directory = Output / f"Run{Index}"
        Command = [
            sys.executable,
            str(Root / "re/automation/InferenceGrid/RunFeatureCatalogue.py"),
            "--directory",
            str(Directory),
            "--fusion-catalogue",
            str(Root / "re/Fusion/PlannerCatalog/Data/Catalog.sqlite"),
            "--author-samples",
            "--authoring-cases",
            str(Cases / (Name + ".json")),
            "--capture-mode",
            Mode,
            "--authoring-grid",
            Grid,
            "--workers",
            "4",
            "--prepare-only",
        ]
        Result = subprocess.run(
            Command, cwd=Root, capture_output=True, text=True, timeout=60
        )
        (Output / f"Run{Index}Stdout.json").write_text(Result.stdout)
        (Output / f"Run{Index}Stderr.txt").write_text(Result.stderr)
        Row = {
            "case": Name,
            "mode": Mode,
            "grid": Grid,
            "returncode": Result.returncode,
            "expected_returncode": ExpectedCode,
            "passed": Result.returncode == ExpectedCode,
            "stdout_sha256": sha256(Result.stdout.encode()).hexdigest(),
            "stderr_sha256": sha256(Result.stderr.encode()).hexdigest(),
        }
        if ExpectedCode == 0 and Result.returncode == 0:
            Summary = loads(Result.stdout)
            Plan = loads((Directory / "AuthoringPlan.json").read_bytes())
            Row["samples"] = Summary["samples"]
            Row["scope_ids"] = sorted(
                {Value["feature"] for Value in Plan["samples"].values()}
            )
            Row["plan_sha256"] = sha256(
                (Directory / "AuthoringPlan.json").read_bytes()
            ).hexdigest()
            Row["passed"] = (
                Row["passed"]
                and Summary["status"] == "prepared"
                and Summary["samples"] == ExpectedSamples
            )
        elif ExpectedCode != 0:
            Row["atomic_refusal"] = not (Directory / "AuthoringPlan.json").exists()
            Row["diagnostic"] = Result.stderr.strip()
            Row["passed"] = (
                Row["passed"]
                and Row["atomic_refusal"]
                and Result.stderr.startswith("catalogue run refused:")
            )
        Runs.append(Row)
    Report = {
        "schema": 1,
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=Root, text=True
        ).strip(),
        "python": sys.version,
        "native_calls": 0,
        "model_calls": 0,
        "runs": Runs,
        "status": "passed" if all(Row["passed"] for Row in Runs) else "failed",
    }
    (Output / "ProcessReport.json").write_text(
        dumps(Report, indent=2, sort_keys=True) + "\n"
    )
    print(dumps(Report, sort_keys=True))
    return 0 if Report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(MainSmoke())
