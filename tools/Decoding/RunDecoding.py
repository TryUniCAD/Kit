# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser
from functools import partial as Partial
from json import loads as JsonDecode, dumps as JsonEncode
from pathlib import Path as FilePath
from sqlite3 import Error as LedgerError

from tools.Decoding.Cache.StageSpec import StageSpec
from tools.Decoding.Cache.StageStore import StageStore
from tools.Decoding.CheckPaths import CheckPaths
from tools.Decoding.RunEvidence import RunEvidence
from tools.Decoding.Experiments.ReadJson import ReadObject
from tools.Decoding.ToolDigest import ToolDigest


# a public cached entry point makes repeated offline investigations measurable and reproducible
def RunDecoding() -> None:
    Parser = ArgumentParser(description="Cached offline decoding evidence analysis")
    _ = Parser.add_argument("--input", type=FilePath, required=True)
    _ = Parser.add_argument("--output", type=FilePath, required=True)
    _ = Parser.add_argument("--cache", type=FilePath, required=True)
    _ = Parser.add_argument("--decoder-version", required=True)
    _ = Parser.add_argument("--report", type=FilePath)
    Options = Parser.parse_args()
    Store = None
    try:
        CheckPaths(
            (Options.input, Options.output, Options.cache)
            + ((Options.report,) if Options.report else ())
        )
        SourceBytes = Options.input.read_bytes()
        Request = ReadObject(JsonDecode(SourceBytes))
        Operation = Request["operation"]
        if not isinstance(Operation, str):
            raise ValueError("operation must be text")
        Store = StageStore(Options.cache)
        SpecValue = StageSpec(
            Operation,
            ToolDigest(),
            Options.decoder_version,
            {},
            (SourceBytes,),
        )
        Result = Store.RunStage(SpecValue, Partial(RunEvidence, Request))
        _ = Options.output.write_bytes(Result)
        if Options.report:
            _ = Options.report.write_text(
                JsonEncode(Store.ReadReport(), indent=2) + "\n"
            )
    except (
        ValueError,
        KeyError,
        TypeError,
        ZeroDivisionError,
        OSError,
        LedgerError,
    ) as Error:
        Parser.error(str(Error))
    finally:
        if Store is not None:
            Store.CloseStore()


if __name__ == "__main__":
    RunDecoding()
