# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose


def CheckControls(case, observed):
    contracts = case["options"]["program"]["bindings"]
    bindings = observed.get("parameter_bindings", {})
    if set(bindings) != set(case["parameters"]) or set(contracts) != set(case["parameters"]):
        raise ValueError("SOLIDWORKS written recipe lacks driving parameter witnesses")
    for name, value in case["parameters"].items():
        binding = bindings[name]
        if (
            binding["owner"] != contracts[name]["owner"]
            or binding["field"] != contracts[name]["field"]
            or not isclose(binding["value"], value, rel_tol=1e-9, abs_tol=1e-7)
        ):
            raise ValueError("SOLIDWORKS native parameter owner or value differs")
    if observed["units_code"] != (3 if case["options"]["variant"] == "units-inch" else 5):
        raise ValueError("SOLIDWORKS written recipe display unit witness differs")


def CheckTreeUnchanged(baseline, observed):
    # SOLIDWORKS lists the flat-pattern sketch folder before or after its sibling bends between rebuilds
    def tree(reading):
        return sorted(((feature["name"], feature["type"], feature["suppressed"]) for feature in reading["feature_tree"]),
                      key=lambda row: row[1] == "FoldUpDownSketchFolder")
    if "feature_tree" in baseline and tree(baseline) != tree(observed):
        raise ValueError("SOLIDWORKS edit changed the feature tree")
