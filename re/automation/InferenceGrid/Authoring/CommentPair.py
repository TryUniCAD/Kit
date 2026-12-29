# SPDX-License-Identifier: MIT

from hashlib import sha256
import json
from pathlib import Path

from InferenceGrid.Authoring.ReadCases import KRecipeModes, MakeCase
from InferenceGrid.Authoring.RecipeAccess import CanBuildRecipe
from InferenceGrid.FeatureSpecs import PairIdentities, ReadRecipe, ReadSeeds, SpecPath
from Records import canonical, digest

# the contrast is a diagnostic outside the executable feature registry
FEATURE = "family:state:comments-folder"

# the recipe fixes the text and the conditions for any future measurement
RECIPE_PIN = "815398c345998b0ce94972a4c82bc35fa2c63cc8790b6156fd944c4f96e22603"

# expected identities are declared independently of any future observations
INTENT = {
    "part_id": "synthetic-comments29-part",
    "active_configuration": "synthetic-comments29-configuration",
    "folder_id": "synthetic-comments29-folder",
    "feature_owner_id": "synthetic-comments29-feature-owner",
    "text": "KIT COMMENTS TRAINING 29",
}


# independent observation checks bind the exact predeclared intent bytes
def IntentBytes(intent):
    return (
        json.dumps(intent, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    ).encode("utf-8")


# only the complete ordered part contrast can produce a training plan
def CommentPlan(request, catalogues, revision, mode, grid):
    cases = request.get("cases")
    if not isinstance(cases, list) or not any(
        isinstance(row, dict) and row.get("feature") == FEATURE for row in cases
    ):
        return None
    expected = [
        {
            "application": "solidworks",
            "feature": FEATURE,
            "document_kind": "part",
            "parameters": {"comment_count": count},
        }
        for count in (0, 1)
    ]
    if (
        mode != "discovery"
        or grid != "baseline"
        or set(catalogues) != {"solidworks"}
        or canonical(request) != canonical({"schema_version": 1, "cases": expected})
    ):
        raise ValueError(
            "comment training requires the empty then one discovery baseline pair"
        )
    catalogue = catalogues["solidworks"]
    seed = "family:extrude:boss-base-extrude"
    if seed not in catalogue["features"]:
        raise ValueError(
            "comment training requires the P03 boss in the selected catalogue"
        )
    raw = Path(__file__).with_name("CommentRecipe.json").read_bytes()
    if sha256(raw).hexdigest() != RECIPE_PIN:
        raise ValueError("comment training recipe pin mismatch")
    recipe = ReadRecipe(
        json.loads(raw), ReadSeeds(json.loads(SpecPath.read_bytes())), PairIdentities()
    )
    allowed = {key: CanBuildRecipe("solidworks", recipe, key) for key in KRecipeModes}
    if (
        any(allowed.values())
        or sum(INTENT["text"] in step for step in recipe["build"]) != 1
    ):
        raise ValueError("comment training requires the reviewed non-executable recipe")
    case = MakeCase("solidworks", seed, {}, mode, Required=True)["case"]
    nominal = {key: value for key, value in case.items() if key != "id"}
    if nominal != {
        "recipe": "P03",
        "parameters": {"width_mm": 40, "height_mm": 20, "depth_mm": 10},
        "options": {"basis": "XY", "direction": 1, "termination": "blind"},
    }:
        raise ValueError("comment training requires the nominal P03 geometry")
    geometry = {
        "normalized_seed": nominal,
        "analytical_expectation": {
            "bodies": recipe["expect"]["bodies"],
            "volume_mm3": int(recipe["expect"]["volume_value_mm3"]),
            "centroid_mm": [
                nominal["parameters"][axis] / 2
                for axis in ("width_mm", "height_mm", "depth_mm")
            ],
        },
    }
    arms = []
    for count in (0, 1):
        arm = {
            "arm": "one" if count else "empty",
            "comment_count": count,
            "expected_entries": (
                [
                    {
                        "feature_owner_id": INTENT["feature_owner_id"],
                        "text": INTENT["text"],
                    }
                ]
                if count
                else []
            ),
            "geometry": geometry,
        }
        arms.append({"diagnostic_id": digest(arm), **arm})
    pair = {
        "scope": "synthetic_training_only",
        "execution_available": False,
        "admission": {"allowed_by_mode": allowed},
        "written_recipe_id": recipe["id"],
        "written_recipe_sha256": RECIPE_PIN,
        "intent_sha256": sha256(IntentBytes(INTENT)).hexdigest(),
        "intent": INTENT.copy(),
        "arms": arms,
    }
    pins = {"solidworks": catalogue["catalogue_sha256"]}
    return {
        "schema_version": 1,
        "source_revision": revision,
        "mode": mode,
        "catalogues": pins,
        "samples": {},
        "comment_pair": pair,
        "features": {
            "solidworks": {FEATURE: {"status": "authoring_recipe_unavailable"}}
        },
        "inputs_sha256": digest([revision, pins, mode, grid, request, pair]),
    }
