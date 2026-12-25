# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser, REMAINDER
from json import loads, dumps
from os.path import join as JoinPath, realpath as RealPath
from pathlib import Path
from tools.Decoding.Structure.AlignGraphs import AlignGraphs
from tools.Decoding.Structure.ReduceHistory import ReduceHistory
from tools.Decoding.Structure.CommandOracle import CommandOracle


# resolved paths cannot leave the declared workspace through traversal or symlinks
def WorkspacePath(Workspace: Path, NameText: str) -> Path:
    RootPath = str(Workspace)
    Candidate = RealPath(JoinPath(RootPath, NameText))
    if Candidate == RootPath or not Candidate.startswith(JoinPath(RootPath, "")):
        raise ValueError("path must stay inside workspace")
    return Path(Candidate)


# an existing directory defines the permitted file boundary for this invocation
def OpenWork(WorkPath: Path) -> Path:
    Workspace = WorkPath.resolve(strict=True)
    if not Workspace.is_dir():
        raise ValueError("workspace must be a directory")
    return Workspace


# one offline entry point makes graph analysis reproducible from archived json files
def MainEntry() -> None:
    Parser = ArgumentParser(
        description="Offline structure alignment and failure reduction"
    )
    _ = Parser.add_argument("--workspace", type=Path, default=Path.cwd())
    Commands = Parser.add_subparsers(dest="action", required=True)
    Aligner = Commands.add_parser("align")
    _ = Aligner.add_argument("--left", required=True)
    _ = Aligner.add_argument("--right", required=True)
    _ = Aligner.add_argument("--max-states", dest="MaxStates", type=int, default=100000)
    Reduce = Commands.add_parser("reduce")
    _ = Reduce.add_argument("--input", required=True)
    _ = Reduce.add_argument("--signature", required=True)
    _ = Reduce.add_argument("--max-evals", dest="MaxEvals", type=int, default=1000)
    _ = Reduce.add_argument("--timeout", type=float, default=30)
    _ = Reduce.add_argument("--predicate", nargs=REMAINDER, required=True)
    for Command in (Aligner, Reduce):
        _ = Command.add_argument("--output", required=True)
    Options = Parser.parse_args()
    try:
        Workspace = OpenWork(Options.workspace)
        OutputPath = WorkspacePath(Workspace, Options.output)
        Result: object
        if Options.action == "align":
            Result = AlignGraphs(
                loads(
                    WorkspacePath(Workspace, Options.left).read_text(encoding="utf-8")
                ),
                loads(
                    WorkspacePath(Workspace, Options.right).read_text(encoding="utf-8")
                ),
                Options.MaxStates,
            )
        else:
            Payload = loads(
                WorkspacePath(Workspace, Options.input).read_text(encoding="utf-8")
            )
            Result = ReduceHistory(
                Payload["history"],
                CommandOracle(Options.predicate, Options.timeout),
                Options.signature,
                Payload.get("simplifications", []),
                Options.MaxEvals,
            )
        with OutputPath.open("x", encoding="utf-8") as OutputFile:
            _ = OutputFile.write(dumps(Result, indent=2, allow_nan=False) + "\n")
    except (ValueError, KeyError, TypeError, OSError) as Error:
        Parser.error(str(Error))


if __name__ == "__main__":
    MainEntry()
