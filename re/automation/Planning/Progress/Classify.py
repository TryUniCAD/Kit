import re


def classify_items(snapshot):
    formats = {"SOLIDWORKS": {}, "Fusion": {}}
    for item in snapshot["Items"]:
        if item.get("isArchived"):
            continue
        fields = {
            value["field"]["name"]: value.get("text", value.get("name", ""))
            for value in item["fieldValues"]["nodes"] if "field" in value
        }
        area = fields.get("Area")
        if area not in formats or fields.get("Scope type") != "Decoding scope":
            continue
        scope = fields.get("Scope ID", "")
        if not scope.startswith("sw:" if area == "SOLIDWORKS" else "fusion:"):
            raise ValueError("Feature scope has a missing or inconsistent identity")
        progress = fields.get("Feature progress", "").strip().casefold()
        recorded = fields.get("Recorded status", "").strip().casefold()
        evidence = fields.get("Verification evidence", "").strip()
        state = "Not completed"
        if progress == "verified":
            if not re.fullmatch(r"https://github\.com/TryUniCAD/Kit/blob/[0-9a-f]{40}/[A-Za-z0-9_./-]+(?:#L[0-9]+)?", evidence):
                raise ValueError("Verified features require a revision pinned repository evidence link: " + scope)
            state = "Verified"
        elif progress == "complete" or (not progress and (
            fields.get("Status") in {"In Progress", "Done"} or recorded in {"complete", "implemented"}
        )):
            state = "Complete"
        elif progress not in {"", "not completed"}:
            raise ValueError("Unknown Feature progress value: " + scope)
        row = {"Scope": scope, "Name": (item.get("content") or {}).get("title", fields.get("Title", scope)),
               "State": state, "Evidence": evidence, "Status": fields.get("Status", ""),
               "Recorded": recorded, "Item": item["id"]}
        prior = formats[area].get(scope)
        if prior:
            if any(prior[key] != row[key] for key in ("State", "Evidence", "Status", "Recorded")):
                raise ValueError("Conflicting duplicate project scope: " + scope)
            continue
        formats[area][scope] = row
    if any(not rows for rows in formats.values()):
        raise ValueError("Both format inventories must be present; refusing a misleading empty bar")
    return {area: sorted(rows.values(), key=lambda row: row["Scope"]) for area, rows in formats.items()}
