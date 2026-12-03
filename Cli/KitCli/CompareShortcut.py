# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from argparse import ArgumentParser
from pathlib import Path as FilePath
from uuid import uuid4 as NewIdentity

from KitCli.RunDefaults.FindCheckout import FindCheckout
from KitCli.ComparisonPattern import PickPattern


# folder comparisons should reuse the established semantic comparator without requiring research plumbing
def CompareShortcut(Arguments: list[str]) -> list[str]:
    if not Arguments or Arguments[0] != "compare":
        return Arguments
    Parser = ArgumentParser(
        prog="kit compare",
        description="Cross check two decoded JSON folders by relative path",
    )
    _ = Parser.add_argument("Left", metavar="LEFT", type=FilePath)
    _ = Parser.add_argument("Right", metavar="RIGHT", type=FilePath)
    _ = Parser.add_argument("--root", type=FilePath, help="Trusted research checkout")
    _ = Parser.add_argument(
        "-o", "--output", type=FilePath, help="New report directory"
    )
    _ = Parser.add_argument(
        "--unit",
        choices=("mm", "cm", "m", "in", "ft"),
        help="Both geometry units default to mm",
    )
    _ = Parser.add_argument("--left-unit", choices=("mm", "cm", "m", "in", "ft"))
    _ = Parser.add_argument("--right-unit", choices=("mm", "cm", "m", "in", "ft"))
    _ = Parser.add_argument("--pattern", default=None)
    _ = Parser.add_argument("--tolerances", type=FilePath)
    Options = Parser.parse_args(Arguments[1:])
    RootPath = Options.root or FindCheckout()
    OutputPath = Options.output or (
        FilePath.home() / ".kit/Comparisons" / NewIdentity().hex
    )
    if Options.output is None:
        _ = OutputPath.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    Forwarded = [
        "research",
        "--root",
        str(RootPath),
        "compare",
        str(Options.Left),
        str(Options.Right),
        "--output",
        str(OutputPath),
        "--pattern",
        Options.pattern or PickPattern(Options.Left, Options.Right),
    ]
    if Options.left_unit is not None or Options.right_unit is not None:
        if (
            Options.unit is not None
            or Options.left_unit is None
            or Options.right_unit is None
        ):
            raise ValueError(
                "Supply either --unit or both --left-unit and --right-unit"
            )
        Forwarded.extend(
            ("--left-unit", Options.left_unit, "--right-unit", Options.right_unit)
        )
    else:
        Forwarded.extend(("--unit", Options.unit or "mm"))
    if Options.tolerances is not None:
        Forwarded.extend(("--tolerances", str(Options.tolerances)))
    return Forwarded
