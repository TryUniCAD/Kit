from collections import defaultdict


def routes(groups, *, catalogue_sha256=None, level_three=None):
    measured = defaultdict(set)
    for key, group in groups.items():
        rule = group["rule"]
        if rule["reason"] != "native_source_comparison_mismatch" or not rule["field"]:
            continue
        for case, files in group["cases"].items():
            for saved in files:
                measured[(case, saved["file"], saved["sha256"])].add(tuple(rule["field"]))
    selected = (set(level_three["group_keys"])
                if level_three and level_three["catalogue_sha256"] == catalogue_sha256 else set())
    result = {}
    for key, group in groups.items():
        reason = group["rule"]["reason"]
        complex_mismatch = reason == "native_source_comparison_mismatch" and any(
            len(measured[(case, saved["file"], saved["sha256"])]) > 1
            for case, files in group["cases"].items() for saved in files
        )
        if reason == "reader_refusal" or complex_mismatch:
            result[key] = ("gpt-6.2-sol", "high" if key in selected else "medium")
        else:
            result[key] = ("gpt-6.1-terra", "low")
    return result
