from typing import Any


# transport shaped fixtures exercise the command boundary without requiring organization credentials
def MakeSnapshot() -> dict[str, Any]:
    ItemRows = []
    for AreaName, PrefixName in (("SOLIDWORKS", "sw:"), ("Fusion", "fusion:")):
        for Index, StatusName in enumerate(("Todo", "In Progress", "Done", "Done")):
            FieldData = {
                "Title": "Feature <example> & details",
                "Area": AreaName,
                "Scope ID": PrefixName + str(Index),
                "Scope type": "Decoding scope",
                "Status": StatusName,
            }
            if Index == 3:
                FieldData["Feature progress"] = "Verified"
                FieldData["Verification evidence"] = (
                    "https://github.com/TryUniCAD/Kit/blob/" + "a" * 40 + "/Report.md"
                )
            ItemRows.append(
                {
                    "id": AreaName + str(Index),
                    "fieldValues": {
                        "nodes": [
                            {"field": {"name": FieldName}, "text": FieldValue}
                            for FieldName, FieldValue in FieldData.items()
                        ]
                    },
                }
            )
    return {
        "Project": "https://github.com/orgs/TryUniCAD/projects/1",
        "Items": ItemRows,
    }
