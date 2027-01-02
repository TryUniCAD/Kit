# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from CaptureTools.Catalogue.Recipes.RecipeControls import DrivingControl

PINS={"curve-composite":"65fb548b9d823afd3e0985ddabf0331ca82c596587aa23a22150b9df409a7b5b",
      "curve-ref-points":"7d08ba944b6de7e0cc0649529d7b296a173587c7d56af90b1fcb35ebce9fe3bd",
      "curve-helix":"6064e80c45afc9e84f11b9d65ceac5e3b44da5dcaf6cae66dc57f32afcbe6364",
      "curve-spiral":"a9a31895b4135b69cb114090bfe51d505f2780ccf7afb3833bd071abb4acdcc3",
      "curve-xyz":"efc37ad0db29ef2ad35904b7ad3c4b510d63971ddfb90d38c89d3945ee310ac5"}
KCurveBuilders={name:{"applications":("solidworks",),"modes":("qualification",),"profile":"curve_source",
    "operation":"reference_curve","extent":"none","effect":"none" if name in ("curve-spiral","curve-xyz") else "keeps",
    "seed":"cylinder" if name=="curve-helix" else "block" if name in ("curve-composite","curve-ref-points") else None,"defaults":{},"units":{},"domains":{},"native_fields":{},
    "basis":("XY",),"direction":(1,),"supported_variants":() if name=="curve-xyz" else ("units-inch",),"unsupported_variants":("variable-pitch","tapered") if name=="curve-helix" else (),
    "written_edit":None,"written_recipe_sha256":pin} for name,pin in PINS.items()}

KCurveBuilders["curve-helix"].update(DrivingControl(
    "CurveFeature", "height_mm", "helix.height", 10.0, (4.0, 20.0), "mm", 14.0))
KCurveBuilders["curve-helix-revolution"] = {**KCurveBuilders["curve-helix"], "unsupported_variants": (), "written_recipe_sha256": "064be59066a62d592ee44cf37d6e1280770ef542db593a4b472df6e878299100", **DrivingControl(
    "CurveFeature", "pitch_mm", "helix.pitch", 2.0, (1.0, 4.0), "mm", 3.0)}
KCurveBuilders["curve-spiral"].update(DrivingControl(
    "CurveFeature", "pitch_mm", "spiral.pitch", 5.0, (3.0, 8.0), "mm", 4.0))
KCurveBuilders["curve-composite"].update(DrivingControl(
    "CurveFeature", "first_source", "composite.first_source", 0, (0, 1), "choice", 1, Planned=False))
KCurveBuilders["curve-ref-points"].update(DrivingControl(
    "CurveFeature", "point_count", "point_curve.points", 2, (2, 3), "choice", 3, Planned=False))
