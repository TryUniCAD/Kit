# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser
from copy import deepcopy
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
assert sha256(raw).hexdigest() == "222442a91229b65c7f8ff6085c66bbce977fe801f2ee3e2d936cce74ba7c82dd"
fixture = loads(raw)
assert fixture["native_source_revision"] == "8e23248054d1d44ee20342bcd3a95982fde51061" and fixture["native_verified_samples"] == 4
passed = []
for row in fixture["rows"]:
    case = CompileRecipe({"recipe": "scale-body", "parameters": {"factor": row["factor"]}, "options": {"variant": row["variant"]}})
    CheckSolidShape(case, row["reading"])
    passed.append({"label": row["label"], "factor": row["factor"], "variant": row["variant"], "measurement_sha256": row["measurement_sha256"]})
assert len(passed) == 8
faults = ["missing_witness", "null_witness", "second_body", "boolean_body_count", "surface_body", "wrong_name", "shifted_bound", "duplicate_corner", "nonplanar_face", "wrong_face_owner", "float_equality", "different_seed_body", "duplicate_membership", "selected_body_mismatch"]
refused = []
row = fixture["rows"][0]
case = CompileRecipe({"recipe": "scale-body", "parameters": {"factor": row["factor"]}, "options": {"variant": row["variant"]}})
for fault in faults:
    reading = deepcopy(row["reading"])
    operation = next(x for x in reading["feature_tree"] if x["name"] == "RecipeFeature")["operation"]
    source = operation["source_body"]
    if fault == "missing_witness": operation.pop("source_body")
    elif fault == "null_witness": operation["source_body"] = None
    elif fault == "second_body": source["body_count"] = 2
    elif fault == "boolean_body_count": source["body_count"] = True
    elif fault == "surface_body": source["surface_body_count"] = 1
    elif fault == "wrong_name": source["body_name"] = "OtherBody"
    elif fault == "shifted_bound": source["bounds_mm"][3] += 1
    elif fault == "duplicate_corner": source["vertices_mm"][0] = deepcopy(source["vertices_mm"][1])
    elif fault == "nonplanar_face": source["face_planar"][0] = False
    elif fault == "wrong_face_owner": source["face_owner_equalities"][0] = 0
    elif fault == "float_equality": source["face_owner_equalities"][0] = 1.0
    elif fault == "different_seed_body": source["seed_face_body_equalities"][0] = 0
    elif fault == "duplicate_membership": source["face_seed_matches"][0] = 2
    elif fault == "selected_body_mismatch": operation["body_count"] = 1; operation["body_names"] = ["SeedBody"]
    try:
        CheckSolidShape(case, reading)
    except ValueError as error:
        refused.append({"fault": fault, "reason": str(error)})
    else:
        raise AssertionError("tampered source identity admitted: " + fault)
assert len(refused) == 14 and args.input.read_bytes() == raw
report = {"schema": 1, "native_source_revision": fixture["native_source_revision"], "native_audit_sha256": fixture["native_audit_sha256"], "input_sha256": sha256(raw).hexdigest(), "authentic_verified_readings": passed, "tamper_refusals": refused, "native_oracle_used": False, "decoder_executed": False, "original_artifacts_changed": False, "new_delivery_native_qualification_claimed": False}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
print("8authentic-whole-verifier-positives;14source-identity-tamper-refusals; native8eonly")
