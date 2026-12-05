# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
from json import dumps, loads
from math import isfinite
from pathlib import Path

from CaptureTools.Catalogue.Fusion.FusionRecipes import KFusionRecipes, KFusionSpecHash


def CompileFusion(Case):
    if not isinstance(Case, dict) or set(Case) - {"recipe", "parameters", "options"}:
        raise ValueError("fusion recipe accepts only recipe parameters and options")
    Recipe = Case.get("recipe")
    if not isinstance(Recipe, str) or Recipe not in KFusionRecipes:
        raise ValueError("fusion recipe has no implemented native binding")
    Descriptor = KFusionRecipes[Recipe]
    Supplied, Options = Case.get("parameters", {}), Case.get("options", {})
    if not isinstance(Supplied, dict) or set(Supplied) - Descriptor["defaults"].keys():
        raise ValueError("unknown fusion recipe driving parameter")
    if not isinstance(Options, dict) or set(Options) - {
        "basis",
        "direction",
        "variant",
        "program",
    }:
        raise ValueError("unknown fusion recipe option")
    if (
        Options.get("basis", "XY") != "XY"
        or type(Options.get("direction", 1)) is not int
        or Options.get("direction", 1) != 1
        or Options.get("variant", "baseline") != "baseline"
    ):
        raise ValueError(
            "fusion recipe implements only its written XY baseline variant"
        )
    Parameters = {**Descriptor["defaults"], **Supplied}
    for Name, Value in Parameters.items():
        Lower, Upper = Descriptor["domains"][Name]
        if (
            type(Value) not in (int, float)
            or not isfinite(Value)
            or not Lower <= Value <= Upper
        ):
            raise ValueError(f"fusion recipe parameter outside legal domain: {Name}")
        if Name == "count" and Value != int(Value):
            raise ValueError("fusion pattern count must be an integer")
        Parameters[Name] = float(Value)
    Source = Path(__file__).resolve().parents[3] / "FeatureRecipeSpecs.json"
    if (
        Source.is_symlink()
        or not Source.is_file()
        or Source.stat().st_size > 4 * 1024 * 1024
    ):
        raise ValueError("fusion written recipe requires a bounded regular source")
    Raw = Source.read_bytes()
    if sha256(Raw).hexdigest() != KFusionSpecHash:
        raise ValueError(
            "fusion seed or recipe specification changed without reviewed bindings"
        )
    Root = loads(Raw)
    if Root.get("schema_version") != 1 or not isinstance(Root.get("recipes"), list):
        raise ValueError("fusion written recipe schema changed")
    Rows = [
        Row
        for Row in Root["recipes"]
        if isinstance(Row, dict) and Row.get("id") == Recipe
    ]
    if (
        len(Rows) != 1
        or sha256(
            dumps(
                Rows[0],
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            ).encode()
        ).hexdigest()
        != Descriptor["written_recipe_sha256"]
    ):
        raise ValueError("fusion written recipe changed without a reviewed binding")
    Program = {
        "schema": 1,
        "application": "fusion",
        "recipe_sha256": Descriptor["written_recipe_sha256"],
        "feature_type": Descriptor["feature_type"],
        "seed": Rows[0]["seed"],
        "parameters": Parameters,
        "bindings": Descriptor["native_fields"],
        "unsupported_variations": Rows[0]["variations"],
    }
    if "program" in Options and dumps(
        Options["program"], sort_keys=True, allow_nan=False
    ) != dumps(Program, sort_keys=True, allow_nan=False):
        raise ValueError(
            "fusion compiled program differs from exact recipe recomputation"
        )
    return {
        "recipe": Recipe,
        "parameters": Parameters,
        "options": {
            "basis": "XY",
            "direction": 1,
            "variant": "baseline",
            "program": Program,
        },
    }


def RecipeUnit(Case, Name):
    return KFusionRecipes[Case["recipe"]]["units"][Name]


def FusionEdits(Case):
    Normal = CompileFusion({Key: Value for Key, Value in Case.items() if Key != "id"})
    Descriptor = KFusionRecipes[Normal["recipe"]]
    Edits = []
    for Name, Current in Normal["parameters"].items():
        Lower, Upper = Descriptor["domains"][Name]
        Written = Descriptor["written_edit"]
        if (
            Written is not None
            and Name == Written[0]
            and Current == Descriptor["defaults"][Name]
        ):
            Changed = Written[1]
        elif Name == "count":
            Changed = Current + 1 if Current < Upper else Current - 1
        else:
            Changed = Current + max(abs(Current) / 20, 0.1)
            if Changed > Upper:
                Changed = Current - max(abs(Current) / 20, 0.1)
        if Changed == Current or not Lower <= Changed <= Upper:
            raise ValueError("fusion recipe has no distinct legal parameter edit")
        Edited = CompileFusion(
            {
                "recipe": Normal["recipe"],
                "parameters": {**Normal["parameters"], Name: Changed},
            }
        )
        Edits.append({"parameter": Name, "value": Changed, "case": Edited})
    return Edits
