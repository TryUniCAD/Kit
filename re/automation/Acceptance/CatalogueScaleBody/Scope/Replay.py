# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser
from hashlib import sha256
from json import loads, dumps
from pathlib import Path
from sys import path

path.insert(0, str(Path(__file__).resolve().parents[3]))
from CaptureTools.Catalogue.Recipes.CompileRecipe import CompileRecipe
from CaptureTools.Catalogue.SolidWorks.CheckSolidShape import CheckSolidShape

parser = ArgumentParser(allow_abbrev=False)
parser.add_argument("--input", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
assert not args.output.exists()
raw = args.input.read_bytes()
assert sha256(raw).hexdigest() == "449b929f80bcddeeac0dc0584c13f7d438295656d59a2e8976e7d85d81be2623"
fixture = loads(raw)
assert fixture["native_source_revision"] == "967081b68d1bb5b12f9165bca4f96ca70b81ec16" and fixture["original_native_verified"] == 0
outcomes = []
for case in fixture["cases"]:
    for witness in case["readings"]:
        reading = witness["reading"]
        feature = next(x for x in reading["feature_tree"] if x["name"] == "RecipeFeature")
        assert feature["operation"]["body_count"] == 0 and feature["operation"]["body_names"] == []
        assert "source_body" not in feature["operation"]
        compiled = CompileRecipe({"recipe": "scale-body", "parameters": {"factor": witness["factor"]}, "options": {"variant": witness["variant"]}})
        try:
            CheckSolidShape(compiled, reading)
        except ValueError as error:
            assert str(error) == "SOLIDWORKS scale lacks an independent rollback source witness", str(error)
            outcomes.append({"factor": witness["factor"], "label": witness["label"], "measurement_sha256": case["measurement_sha256"], "reason": str(error)})
        else:
            raise AssertionError("old source-pinned measurement was admitted without source identity")
assert len(outcomes) == 38
assert args.input.read_bytes() == raw
report = {"schema": 1, "old_source_revision": fixture["native_source_revision"], "input_sha256": sha256(raw).hexdigest(), "old_whole_native_admitted": 0, "missing_source_witness_refusals": outcomes, "native_oracle_used": False, "decoder_executed": False, "original_verdicts_changed": False, "new_source_witness_native_verified": False}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
print("retained38whole-verifier-refusals; old967notadmitted; new-native-witness-unverified")
