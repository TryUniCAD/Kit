# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser
from json import dump, load
from pathlib import Path
from tools.Decoding.Experiments.SelectSamples import SelectSamples
from tools.Decoding.Experiments.SearchFormulas import SearchFormulas
from tools.Decoding.Experiments.RankFeatures import RankFeatures
from tools.Decoding.Experiments.ReadJson import ReadObject


# one offline entry point makes all research algorithms usable from evidence files
def RunExperiments() -> None:
    Parser = ArgumentParser(description="Offline research evidence algorithms")
    _ = Parser.add_argument("--input", type=Path, required=True)
    _ = Parser.add_argument("--output", type=Path, required=True)
    Options = Parser.parse_args()
    try:
        with Options.input.open(encoding="utf-8") as Stream:
            Request = ReadObject(load(Stream))
        Operation = Request["operation"]
        Result: object
        if Operation == "select":
            Result = SelectSamples(Request)
        elif Operation == "formulas":
            Result = SearchFormulas(Request)
        elif Operation == "prioritize":
            Result = RankFeatures(Request)
        else:
            raise KeyError(Operation)
        with Options.output.open("w", encoding="utf-8") as Stream:
            dump(Result, Stream, indent=2, sort_keys=True)
            _ = Stream.write("\n")
    except (ValueError, KeyError, TypeError, ZeroDivisionError, OSError) as Error:
        Parser.error(str(Error))


if __name__ == "__main__":
    RunExperiments()
