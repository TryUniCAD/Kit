# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

KFusionRecipes = {
    "hole-simple": {
        "feature_type": "HoleFeature",
        "mode": "discovery",
        "defaults": {"diameter_mm": 6.0, "hole_depth_mm": 5.0},
        "domains": {"diameter_mm": [1.0, 16.0], "hole_depth_mm": [1.0, 9.0]},
        "units": {"diameter_mm": "mm", "hole_depth_mm": "mm"},
        "native_fields": {
            "diameter_mm": "holeDiameter",
            "hole_depth_mm": "extentDefinition.distance",
        },
        "written_edit": ["diameter_mm", 8.0],
        "written_recipe_sha256": "b3cdc1ad9f938c980e9a3208943e7f289c6db05e0b04d19dffe368d6f9b6abb7",
    },
    "chamfer-distance-distance": {
        "feature_type": "ChamferFeature",
        "mode": "discovery",
        "defaults": {"distance_x_mm": 2.0, "distance_y_mm": 3.0},
        "domains": {"distance_x_mm": [0.5, 8.0], "distance_y_mm": [0.5, 8.0]},
        "units": {"distance_x_mm": "mm", "distance_y_mm": "mm"},
        "native_fields": {
            "distance_x_mm": "edgeSets.item(0).distanceOne",
            "distance_y_mm": "edgeSets.item(0).distanceTwo",
        },
        "written_edit": None,
        "written_recipe_sha256": "f9954594b1331781940b35829f7d3ee59951aa2a92d0c6b3304b4bb7cf955c7f",
    },
    "pattern-linear": {
        "feature_type": "RectangularPatternFeature",
        "mode": "discovery",
        "defaults": {"count": 3.0},
        "domains": {"count": [2.0, 3.0]},
        "units": {"count": ""},
        "native_fields": {"count": "quantityOne"},
        "written_edit": ["count", 2.0],
        "written_recipe_sha256": "d220dc004c988262da12223bea6f50ca9777841a44db3643e1d16301d77d8f44",
    },
    "pattern-circular": {
        "feature_type": "CircularPatternFeature",
        "mode": "qualification",
        "defaults": {"count": 4.0},
        "domains": {"count": [2.0, 8.0]},
        "units": {"count": ""},
        "native_fields": {"count": "quantity"},
        "written_edit": ["count", 3.0],
        "written_recipe_sha256": "5fa1095ede779e8c895d12d3004c7098d4635b32a6fc765fd7746f4236c2a961",
    },
    "mirror-body": {
        "feature_type": "MirrorFeature",
        "mode": "holdout",
        "defaults": {"seed_width_mm": 40.0},
        "domains": {"seed_width_mm": [5.0, 100.0]},
        "units": {"seed_width_mm": "mm"},
        "native_fields": {"seed_width_mm": "SeedProfile.width"},
        "written_edit": None,
        "written_recipe_sha256": "717a00e18847828fa737ab061aa261ce53f3789d392134e4499369c5f08f52f7",
    },
    "move-body": {
        "feature_type": "MoveFeature",
        "mode": "discovery",
        "defaults": {"dx_mm": 10.0},
        "domains": {"dx_mm": [-50.0, 50.0]},
        "units": {"dx_mm": "mm"},
        "native_fields": {"dx_mm": "definition.xDistance"},
        "written_edit": ["dx_mm", 15.0],
        "written_recipe_sha256": "e12a6a225be01c86f8872db32ff1c1bf2f584215c6aaae9123290f1f9d80eda6",
    },
    "scale-body": {
        "feature_type": "ScaleFeature",
        "mode": "qualification",
        "defaults": {"scale_factor": 2.0},
        "domains": {"scale_factor": [0.25, 4.0]},
        "units": {"scale_factor": ""},
        "native_fields": {"scale_factor": "scaleFactor"},
        "written_edit": None,
        "written_recipe_sha256": "8303177223ed48d7fa113c88ebbb9f41d93db95947cde3ec8d3798cbadf425b3",
    },
    "offset-face": {
        "feature_type": "OffsetFacesFeature",
        "mode": "discovery",
        "defaults": {"distance_mm": 2.0},
        "domains": {"distance_mm": [-5.0, 10.0]},
        "units": {"distance_mm": "mm"},
        "native_fields": {"distance_mm": "distance"},
        "written_edit": ["distance_mm", 3.0],
        "written_recipe_sha256": "89c1e8588057e031ca8309e767b52bd026f4c4fa7a5ccfc929b0dc8361d71394",
    },
}

KFusionSpecHash = "5d88faa6c435ee11153e815f8e4365bdb89c1db2aaeec8e74e7f88252cb19525"
