# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from pathlib import Path as FilePath
from os import environ as KEnvironment

from KitCli.RunDefaults.CheckoutPath import CheckoutPath


# research shortcuts must select a complete local checkout before they execute any workflow
def FindCheckout() -> FilePath:
    Configured = KEnvironment.get("KIT_RESEARCH_CHECKOUT")
    Candidates: tuple[FilePath, ...] = (
        (CheckoutPath(Configured),)
        if Configured
        else (
            FilePath.cwd(),
            *FilePath.cwd().parents,
            FilePath(__file__).resolve().parents[3],
        )
    )
    for Candidate in Candidates:
        if (
            (Candidate / ".git").exists()
            and (Candidate / "src/convert").is_dir()
            and (
                Candidate / "re/automation/InferenceGrid/RunFeatureCatalogue.py"
            ).is_file()
        ):
            return Candidate
    raise ValueError(
        "Run from a trusted Kit checkout or configure ~/.kit/RunDefaults.json"
    )
